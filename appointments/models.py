"""appointments app models — Schedule + Appointment."""
from django.db import models
from doctors.models import Doctor
from patients.models import Patient


class Schedule(models.Model):
    SCHEDULE_ID = models.AutoField(primary_key=True)
    DOCTOR_ID = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='schedules')
    available_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'schedule'
        ordering = ['available_date', 'start_time']

    def __str__(self):
        return f"{self.DOCTOR_ID} | {self.available_date} {self.start_time}-{self.end_time}"


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_consultation', 'In Consultation'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    APPOINTMENT_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    DOCTOR_ID = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    SCHEDULE_ID = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    chief_complaint = models.TextField(blank=True)
    consultation_notes = models.TextField(blank=True)
    cancellation_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'appointment'
        ordering = ['-appointment_date']

    def __str__(self):
        return f"#{self.APPOINTMENT_ID} {self.PATIENT_ID} -> {self.DOCTOR_ID}"

    @property
    def status_label(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    @property
    def status_badge_class(self):
        return {
            'scheduled': 'badge-blue',
            'in_consultation': 'badge-orange',
            'completed': 'badge-green',
            'cancelled': 'badge-red',
        }.get(self.status, 'badge-blue')
