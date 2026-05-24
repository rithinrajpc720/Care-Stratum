from django.contrib import admin
from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('FEEDBACK_ID', 'PATIENT_ID', 'feedback_date', 'emoji_rating')
