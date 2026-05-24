from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('PAYMENT_ID', 'PATIENT_ID', 'amount', 'status', 'payment_date')
    list_filter = ('status',)
