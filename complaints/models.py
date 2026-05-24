"""complaints models."""
from django.db import models
from patients.models import Patient


class Complaint(models.Model):
    STATUS_CHOICES = [('pending', 'Pending Reply'), ('replied', 'Replied')]

    COMPLAINT_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='complaints')
    complaint_text = models.CharField(max_length=500)
    reply_text = models.CharField(max_length=255, null=True, blank=True)
    complaint_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    class Meta:
        db_table = 'complaint'
        ordering = ['-complaint_date']

    def __str__(self):
        return f"Complaint #{self.COMPLAINT_ID}"
