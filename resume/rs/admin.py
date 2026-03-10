from django.contrib import admin
from .models import *

admin.site.register(job_dp, admin.ModelAdmin)
admin.site.register(upload_pdf, admin.ModelAdmin)

# Register your models here.
