from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/patient/', views.patient_register, name='patient_register'),
    path('login/patient/', views.patient_login, name='patient_login'),
    path('register/doctor/', views.doctor_register, name='doctor_register'),
    path('login/doctor/', views.doctor_login, name='doctor_login'),
    path('login/admin/', views.admin_login, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('password-reset/', views.password_reset_request, name='password_reset_request'),
    path('password-reset/verify/', views.password_reset_verify, name='password_reset_verify'),
    path('password-reset/resend/', views.password_reset_resend, name='password_reset_resend'),
    path('password-reset/new/', views.password_reset_new, name='password_reset_new'),
]
