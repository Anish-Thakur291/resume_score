

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import *
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializer import *
from rest_framework import status
from .analyzer import process_resume
from django.shortcuts import render

@login_required
def home(request):
    return render(request, 'index.html')
class job_discription(APIView):
    def get(self, request):
        try:
            queryset = job_dp.objects.all()
            serializer = Jobdescriptionserialzer(queryset, many=True)
            return Response({
                v'status': True,
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'status': False,
                'message': str(e),
                'data': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# class Analyze_r_api(APIView):
#     def get(self, request):
#         return Response({
#             'status': True,
#             'message': 'Use POST to analyze resume',
            
#         })
    
#     def post(self, request):
#         try:
#             data1 = request.data.get("job_dp")
#             if not data1:
#                 return Response({
#                     'status': False,
#                     'message': 'job_discription req.',
#                     # 'data': {}
#                 }, status=status.HTTP_400_BAD_REQUEST)
            
#             serializer = Resumeserializer(data=request.data)
#             if not serializer.is_valid():
#                 return Response({
#                     'status': False,
#                     'message': 'upload file',
#                     'data': serializer.errors
#                 }, status=status.HTTP_400_BAD_REQUEST)
            
#             serializer.save()
#             _data = serializer.data
#             resume_instance = upload_pdf.objects.get(id=_data['id'])
#             resume_path = resume_instance.upload.path
            
#             # Extract and analyze resume
#             extracted_data = process_resume(resume_path, data.get('job_dp'))
#             if extracted_data is None:
#                 return Response({
#                     "status": False,
#                     "message": "Resume processing failed",
#                     "data": {}
#                 }, status=500)
            
#             return Response({
#                 'status': True,
#                 'message': 'resume analyzed',
#                 'data': extracted_data
#             }, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response({
#                 'status': False,
#                 'message': str(e),
#                 'data': {}
#             }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
class Analyze_r_api(APIView):

    def get(self, request):
        return Response({
            "status": True,
            "message": "Use POST to analyze resume"
        })

    def post(self, request):

        try:
  
            job_description = request.data.get("job_dp")

            if not job_description:
                return Response({
                    "status": False,
                    "message": "job_dp is required"
                }, status=400)

          
            serializer = Resumeserializer(data=request.data)

            if not serializer.is_valid():
                return Response({
                    "status": False,
                    "message": "File upload failed",
                    "errors": serializer.errors
                }, status=400)

            serializer.save()

            resume_instance = upload_pdf.objects.get(id=serializer.data["id"])

            resume_path = resume_instance.upload.path

            print("FILE PATH:", resume_path)
            print("JOB DESCRIPTION:", job_description)
            

            
            extracted_data = process_resume(resume_path, job_description)

            print("EXTRACTED DATA:", extracted_data)

         
            if isinstance(extracted_data, dict) and extracted_data.get("error"):
                return Response({
                    "status": False,
                    "message": extracted_data["error"],
                    "data": {}
                }, status=500)

            return Response({
                "status": True,
                "message": "resume analyzed successfully",
                "data": extracted_data
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e),
                "data": {}
            }, status=500)