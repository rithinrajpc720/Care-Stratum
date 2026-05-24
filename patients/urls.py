from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='patient_dashboard'),
    path('profile/', views.profile, name='patient_profile'),
    path('find-doctors/', views.find_doctors, name='patient_find_doctors'),
    path('doctors/<int:doctor_id>/slots/', views.doctor_slots, name='patient_doctor_slots'),
    path('book-appointment/', views.book_appointment, name='patient_book_appointment'),
    path('appointments/', views.appointments, name='patient_appointments'),
    path('appointments/<int:pk>/cancel/', views.appointment_cancel, name='patient_appointment_cancel'),
    path('ehr/', views.ehr, name='patient_ehr'),
    path('prescriptions/', views.prescriptions, name='patient_prescriptions'),
    path('payments/', views.payments, name='patient_payments'),
    path('payments/<int:pk>/pay/', views.payment_pay, name='patient_payment_pay'),
    path('reviews/', views.reviews, name='patient_reviews'),
    path('reviews/add/<int:appointment_id>/', views.review_add, name='patient_review_add'),
    path('reviews/edit/<int:pk>/', views.review_edit, name='patient_review_edit'),
    path('complaints/', views.complaints, name='patient_complaints'),
    path('feedback/', views.feedback_view, name='patient_feedback'),
    path('ai-assistant/', views.ai_assistant, name='patient_ai_assistant'),
]
