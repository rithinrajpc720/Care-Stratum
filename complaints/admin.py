from django.contrib import admin
from .models import Complaint


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('COMPLAINT_ID', 'PATIENT_ID', 'status', 'complaint_date')
    list_filter = ('status',)
