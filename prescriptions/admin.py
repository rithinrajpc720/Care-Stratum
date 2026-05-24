from django.contrib import admin
from .models import Prescription, PrescriptionDrug


class PrescriptionDrugInline(admin.TabularInline):
    model = PrescriptionDrug
    extra = 1


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('PRESCRIPTION_ID', 'PATIENT_ID', 'DOCTOR_ID', 'created_at')
    inlines = [PrescriptionDrugInline]
