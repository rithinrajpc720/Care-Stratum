"""doctors app models."""
from django.db import models
from accounts.models import Login


class Doctor(models.Model):
    APPROVAL_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    DOCTOR_ID = models.AutoField(primary_key=True)
    LOGIN_ID = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='doctor')
    doctor_name = models.CharField(max_length=50)
    department = models.CharField(max_length=50)
    specialization = models.CharField(max_length=100)
    registration_number = models.CharField(max_length=50, blank=True)
    consultation_fee = models.IntegerField(default=500)
    approval_status = models.CharField(max_length=10, choices=APPROVAL_STATUS, default='pending')
    bio = models.TextField(blank=True)
    rating = models.FloatField(default=0.0)
    rejection_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'doctor'
        ordering = ['-created_at']

    def __str__(self):
        return f"Dr. {self.doctor_name}"

    @property
    def is_approved(self):
        return self.approval_status == 'approved'
