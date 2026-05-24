from django.contrib import admin
from .models import Schedule, Appointment


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('SCHEDULE_ID', 'DOCTOR_ID', 'available_date', 'start_time', 'end_time', 'is_booked')
    list_filter = ('is_booked', 'available_date')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('APPOINTMENT_ID', 'PATIENT_ID', 'DOCTOR_ID', 'appointment_date', 'status')
    list_filter = ('status',)
