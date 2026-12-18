import logging

from django.conf import settings
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .analyzer import process_resume
from .job_search import JobSearchError, search_jobs
from .models import job_dp
from .serializer import Jobdescriptionserialzer, Resumeserializer

logger = logging.getLogger(__name__)
MAX_JOB_DESCRIPTION_LENGTH = 20000


@login_required
def home(request):
    return render(request, 'index.html')


class LoginView(auth_views.LoginView):
    template_name = 'login.html'
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['google_login_enabled'] = bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET)
        return context


class job_discription(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            queryset = job_dp.objects.all()
            serializer = Jobdescriptionserialzer(queryset, many=True)
            return Response({
                'status': True,
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        except Exception:
            logger.exception("Failed to list job descriptions")
            return Response({
                'status': False,
                'message': 'Could not load job descriptions.',
                'data': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class Analyze_r_api(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "status": True,
            "message": "Use POST to analyze resume"
        })

    def post(self, request):
        job_description = str(request.data.get("job_dp") or "").strip()

        if not job_description:
            return Response({
                "status": False,
                "message": "job_dp is required"
            }, status=400)

        if len(job_description) > MAX_JOB_DESCRIPTION_LENGTH:
            return Response({
                "status": False,
                "message": "Job description is too long."
            }, status=400)

        serializer = Resumeserializer(data=request.data)

        if not serializer.is_valid():
            errors = serializer.errors
            message = " ".join(str(values[0]) for values in errors.values() if values) or "File upload failed"
            return Response({
                "status": False,
                "message": message
            }, status=400)

        try:
            resume = serializer.save()
            extracted_data = process_resume(resume.upload.path, job_description)
        except Exception:
            logger.exception("Resume analysis request failed")
            return Response({
                "status": False,
                "message": "Something went wrong. Try again.",
                "data": {}
            }, status=500)

        if isinstance(extracted_data, dict) and extracted_data.get("error"):
            logger.error("Resume analysis failed: %s", extracted_data["error"])
            return Response({
                "status": False,
                "message": "Resume could not be analyzed. Try again.",
                "data": {}
            }, status=500)

        recommended_jobs = []
        job_title = str(extracted_data.get("recommended_job_title") or "").strip()
        if job_title:
            try:
                recommended_jobs = [
                    {key: job[key] for key in ("title", "company", "location", "url", "source")}
                    for job in search_jobs(job_title[:100])[:6]
                ]
            except JobSearchError:
                logger.warning("Could not load recommended jobs for %r", job_title)

        return Response({
            "status": True,
            "message": "resume analyzed successfully",
            "data": extracted_data,
            "recommended_job_title": job_title,
            "recommended_jobs": recommended_jobs,
        })

