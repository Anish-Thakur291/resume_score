from .models import *
from rest_framework import serializers
class Jobdescriptionserialzer(serializers.ModelSerializer):
    class Meta:
        model = job_dp
        fields = '__all__'
class Resumeserializer(serializers.ModelSerializer):
    class Meta:
        model=upload_pdf
        fields='__all__'



