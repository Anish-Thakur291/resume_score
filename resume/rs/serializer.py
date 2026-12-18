from rest_framework import serializers

from .models import job_dp, upload_pdf

MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5 MB


class Jobdescriptionserialzer(serializers.ModelSerializer):
    class Meta:
        model = job_dp
        fields = '__all__'


class Resumeserializer(serializers.ModelSerializer):
    class Meta:
        model = upload_pdf
        fields = ['id', 'upload']

    def validate_upload(self, value):
        if value.size > MAX_RESUME_SIZE:
            raise serializers.ValidationError("File is too large. Maximum size is 5 MB.")

        name = (value.name or '').lower()
        if not name.endswith('.pdf'):
            raise serializers.ValidationError("Only PDF files are allowed.")

        header = value.read(5)
        value.seek(0)
        if header[:4] != b'%PDF':
            raise serializers.ValidationError("File is not a valid PDF.")

        return value

