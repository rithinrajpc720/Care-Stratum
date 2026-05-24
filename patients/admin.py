from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('PATIENT_ID', 'patient_name', 'patient_email', 'phone', 'blood_group', 'created_at')
    search_fields = ('patient_name', 'patient_email')
