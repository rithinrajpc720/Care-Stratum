from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('REVIEW_ID', 'PATIENT_ID', 'DOCTOR_ID', 'rating', 'review_date')
    list_filter = ('rating',)
