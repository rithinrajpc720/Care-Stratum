from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='doctor_dashboard'),
    path('profile/', views.profile, name='doctor_profile'),
    path('schedule/', views.schedule, name='doctor_schedule'),
    path('schedule/add/', views.schedule_add, name='doctor_schedule_add'),
    path('schedule/<int:pk>/edit/', views.schedule_edit, name='doctor_schedule_edit'),
    path('schedule/<int:pk>/delete/', views.schedule_delete, name='doctor_schedule_delete'),
    path('appointments/', views.appointments, name='doctor_appointments'),
    path('appointments/<int:pk>/update-status/', views.appointment_update_status, name='doctor_appointment_update'),
    path('ehr/', views.ehr_list, name='doctor_ehr'),
    path('ehr/<int:patient_id>/', views.ehr_detail, name='doctor_ehr_detail'),
    path('ehr/add/<int:appointment_id>/', views.ehr_add, name='doctor_ehr_add'),
    path('ehr/edit/<int:pk>/', views.ehr_edit, name='doctor_ehr_edit'),
    path('prescriptions/', views.prescriptions_list, name='doctor_prescriptions'),
    path('prescriptions/add/<int:appointment_id>/', views.prescription_add, name='doctor_prescription_add'),
    path('billing/', views.billing_view, name='doctor_billing'),
    path('billing/<int:bill_id>/add-item/', views.bill_add_item, name='doctor_bill_add_item'),
    path('reports/', views.reports, name='doctor_reports'),
    path('reviews/', views.reviews, name='doctor_reviews'),
    path('ai-assistant/', views.ai_assistant, name='doctor_ai_assistant'),
]
