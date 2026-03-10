from django.db import models

# Create your models here.
class upload_pdf(models.Model):
    upload=models.FileField(upload_to='resumes/')
    
class job_dp(models.Model):
    job=models.CharField(max_length=100)
    job_dis=models.CharField(max_length=300)

    
    def __str__(self):
        return self.job