"""billing models — Bill + BillItem."""
from django.db import models
from patients.models import Patient
from appointments.models import Appointment


class Bill(models.Model):
    BILL_ID = models.AutoField(primary_key=True)
    PATIENT_ID = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='bills')
    APPOINTMENT_ID = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='bill')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'bill'
        ordering = ['-created_at']

    def __str__(self):
        return f"Bill #{self.BILL_ID}"

    def recompute_total(self):
        self.total_amount = sum((i.amount for i in self.items.all()), 0)
        self.save(update_fields=['total_amount'])


class BillItem(models.Model):
    ITEM_ID = models.AutoField(primary_key=True)
    BILL_ID = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'bill_item'

    def __str__(self):
        return f"{self.description}: {self.amount}"
