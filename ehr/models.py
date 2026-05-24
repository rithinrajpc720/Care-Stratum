"""ehr models — EHealthRecord."""
from django.db import models
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment


class EHealthRecord(models.Model):
    EHR_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='ehrs')
    DOCTOR_ID = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='ehrs')
    APPOINTMENT_ID = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='ehr')
    diagnosis = models.TextField()
    observations = models.TextField(blank=True)
    lab_results = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ehr'
        ordering = ['-created_at']

    def __str__(self):
        return f"EHR #{self.EHR_ID} for {self.PATIENT_ID}"
