"""patients app models."""
from django.db import models
from accounts.models import Login


class Patient(models.Model):
    BLOOD_GROUPS = [
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-'),
    ]

    PATIENT_ID = models.AutoField(primary_key=True)
    LOGIN_ID = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='patient')
    patient_name = models.CharField(max_length=50)
    patient_email = models.EmailField()
    date_of_birth = models.DateField(null=True, blank=True)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUPS, blank=True)
    emergency_contact_name = models.CharField(max_length=50, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    phone = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'patient'
        ordering = ['-created_at']

    def __str__(self):
        return self.patient_name
