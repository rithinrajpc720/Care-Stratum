"""feedback models."""
from django.db import models
from patients.models import Patient


class Feedback(models.Model):
    FEEDBACK_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='feedbacks')
    feedback_date = models.DateField(auto_now_add=True)
    feedback_text = models.TextField()
    emoji_rating = models.CharField(max_length=20, blank=True)

    class Meta:
        db_table = 'feedback'
        ordering = ['-feedback_date']

    def __str__(self):
        return f"Feedback #{self.FEEDBACK_ID}"
