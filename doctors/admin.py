from django.contrib import admin
from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('DOCTOR_ID', 'doctor_name', 'department', 'specialization', 'consultation_fee', 'approval_status', 'rating')
    list_filter = ('approval_status', 'department')
    search_fields = ('doctor_name', 'specialization')
