from django.contrib import admin
from .models import Bill, BillItem


class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 1


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('BILL_ID', 'PATIENT_ID', 'total_amount', 'created_at')
    inlines = [BillItemInline]
