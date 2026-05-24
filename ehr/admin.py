from django.contrib import admin
from .models import EHealthRecord


@admin.register(EHealthRecord)
class EHRAdmin(admin.ModelAdmin):
    list_display = ('EHR_ID', 'PATIENT_ID', 'DOCTOR_ID', 'created_at')
    search_fields = ('diagnosis',)
