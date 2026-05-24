"""prescriptions models."""
from django.db import models
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment


class Prescription(models.Model):
    PRESCRIPTION_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='prescriptions')
    DOCTOR_ID = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='prescriptions')
    APPOINTMENT_ID = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='prescription')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'prescription'
        ordering = ['-created_at']

    def __str__(self):
        return f"Prescription #{self.PRESCRIPTION_ID}"


class PrescriptionDrug(models.Model):
    DRUG_ID = models.AutoField(primary_key=True)
    PRESCRIPTION_ID = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='drugs')
    drug_name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=50)
    frequency = models.CharField(max_length=50)
    duration = models.CharField(max_length=50)
    instructions = models.TextField(blank=True)

    class Meta:
        db_table = 'prescription_drug'

    def __str__(self):
        return f"{self.drug_name} {self.dosage}"
