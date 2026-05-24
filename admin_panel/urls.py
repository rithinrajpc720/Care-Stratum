from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='admin_dashboard'),
    path('departments/', views.departments, name='admin_departments'),
    path('departments/add/', views.department_add, name='admin_department_add'),
    path('departments/<int:pk>/edit/', views.department_edit, name='admin_department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='admin_department_delete'),
    path('doctors/pending/', views.doctors_pending, name='admin_doctors_pending'),
    path('doctors/<int:pk>/approve/', views.doctor_approve, name='admin_doctor_approve'),
    path('doctors/<int:pk>/reject/', views.doctor_reject, name='admin_doctor_reject'),
    path('doctors/approved/', views.doctors_approved, name='admin_doctors_approved'),
    path('doctors/<int:pk>/revoke/', views.doctor_revoke, name='admin_doctor_revoke'),
    path('patients/', views.patients, name='admin_patients'),
    path('complaints/', views.complaints, name='admin_complaints'),
    path('complaints/<int:pk>/reply/', views.complaint_reply, name='admin_complaint_reply'),
    path('feedback/', views.feedbacks, name='admin_feedback'),
]
