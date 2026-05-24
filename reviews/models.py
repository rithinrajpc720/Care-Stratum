"""reviews models — patient reviews on doctors per appointment."""
from django.db import models
from django.db.models import Avg
from django.dispatch import receiver
from django.db.models.signals import post_save, post_delete
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment


class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

    REVIEW_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='reviews')
    DOCTOR_ID = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='reviews')
    APPOINTMENT_ID = models.OneToOneField(Appointment, on_delete=models.SET_NULL, null=True, related_name='review')
    review_date = models.DateField(auto_now_add=True)
    rating = models.IntegerField(choices=RATING_CHOICES)
    review_text = models.CharField(max_length=255)

    class Meta:
        db_table = 'review'
        ordering = ['-review_date']

    def __str__(self):
        return f"Review {self.rating}* by {self.PATIENT_ID}"


def _refresh_doctor_rating(doctor):
    avg = doctor.reviews.aggregate(avg=Avg('rating'))['avg'] or 0.0
    doctor.rating = round(avg, 2)
    doctor.save(update_fields=['rating'])


@receiver(post_save, sender=Review)
def review_saved(sender, instance, **kwargs):
    _refresh_doctor_rating(instance.DOCTOR_ID)


@receiver(post_delete, sender=Review)
def review_deleted(sender, instance, **kwargs):
    _refresh_doctor_rating(instance.DOCTOR_ID)
