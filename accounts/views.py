"""accounts views: landing, login, registration, password reset, logout, 404."""
from datetime import timedelta
import random
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
from django.urls import reverse

from accounts.models import Login, PasswordResetOTP
from accounts.forms import (
    PatientRegisterForm, DoctorRegisterForm, LoginForm,
    PasswordResetRequestForm, OTPVerifyForm, NewPasswordForm,
)
from patients.models import Patient
from doctors.models import Doctor
from admin_panel.models import Department


# ── Public landing ────────────────────────────────────────
def home(request):
    departments = Department.objects.all()[:8]
    stats = {
        'doctors': Doctor.objects.filter(approval_status='approved').count(),
        'departments': Department.objects.count() or 8,
        'patients': Patient.objects.count(),
        'rating': 4.9,
    }
    return render(request, 'public/index.html', {
        'departments': departments,
        'stats': stats,
    })


# ── Patient registration ─────────────────────────────────
def patient_register(request):
    if request.method == 'POST':
        form = PatientRegisterForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            with transaction.atomic():
                login = Login(
                    username=cd['username'],
                    user_type='patient',
                    email=cd['email'],
                    user_phone=cd['phone'],
                )
                login.set_password(cd['password'])
                login.save()
                Patient.objects.create(
                    LOGIN_ID=login,
                    patient_name=cd['full_name'],
                    patient_email=cd['email'],
                    date_of_birth=cd.get('date_of_birth') or None,
                    blood_group=cd.get('blood_group') or '',
                    emergency_contact_name=cd.get('emergency_contact_name') or '',
                    emergency_contact_phone=cd.get('emergency_contact_phone') or '',
                    address=cd.get('address') or '',
                    phone=int(''.join(ch for ch in cd['phone'] if ch.isdigit()) or 0),
                )
            messages.success(request, 'Registration successful! Please login.')
            return redirect('patient_login')
    else:
        form = PatientRegisterForm()
    return render(request, 'auth/patient-register.html', {'form': form})


def patient_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            try:
                user = Login.objects.get(username__iexact=form.cleaned_data['username'], user_type='patient')
                if user.check_password(form.cleaned_data['password']) and user.is_active:
                    _set_session(request, user)
                    return redirect('patient_dashboard')
            except Login.DoesNotExist:
                pass
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'auth/patient-login.html', {'form': form})


# ── Doctor registration ──────────────────────────────────
def doctor_register(request):
    if request.method == 'POST':
        form = DoctorRegisterForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            with transaction.atomic():
                login = Login(
                    username=cd['username'],
                    user_type='doctor',
                    email=cd['email'],
                    user_phone=cd['phone'],
                )
                login.set_password(cd['password'])
                login.save()
                Doctor.objects.create(
                    LOGIN_ID=login,
                    doctor_name=cd['full_name'],
                    department=cd['department'],
                    specialization=cd['specialization'],
                    registration_number=cd['registration_number'],
                    consultation_fee=cd['consultation_fee'],
                    bio=cd.get('bio') or '',
                    approval_status='pending',
                )
            messages.success(request, 'Registration submitted! Awaiting admin approval.')
            return redirect('doctor_login')
    else:
        form = DoctorRegisterForm()
    departments = Department.objects.all()
    return render(request, 'auth/doctor-register.html', {'form': form, 'departments': departments})


def doctor_login(request):
    pending = rejected = False
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            try:
                user = Login.objects.get(username__iexact=form.cleaned_data['username'], user_type='doctor')
                if user.check_password(form.cleaned_data['password']) and user.is_active:
                    doc = user.doctor
                    if doc.approval_status == 'pending':
                        pending = True
                        messages.warning(request, 'Your doctor account is pending admin approval.')
                    elif doc.approval_status == 'rejected':
                        rejected = True
                        messages.error(request, f'Your account was rejected. {doc.rejection_reason}')
                    else:
                        _set_session(request, user)
                        return redirect('doctor_dashboard')
                else:
                    messages.error(request, 'Invalid username or password.')
            except Login.DoesNotExist:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'auth/doctor-login.html', {'form': form, 'pending': pending, 'rejected': rejected})


# ── Admin login ──────────────────────────────────────────
def admin_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            try:
                user = Login.objects.get(username__iexact=form.cleaned_data['username'], user_type='admin')
                if user.check_password(form.cleaned_data['password']) and user.is_active:
                    _set_session(request, user)
                    return redirect('admin_dashboard')
            except Login.DoesNotExist:
                pass
            messages.error(request, 'Invalid admin credentials.')
    else:
        form = LoginForm()
    return render(request, 'auth/admin-login.html', {'form': form})


# ── Password reset flow ──────────────────────────────────
def password_reset_request(request):
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email'].strip().lower()
            try:
                user = Login.objects.get(email__iexact=email, is_active=True)
            except Login.DoesNotExist:
                user = None
            if user:
                otp = f"{random.randint(100000, 999999)}"
                PasswordResetOTP.objects.create(
                    user=user, otp_code=otp,
                    expires_at=timezone.now() + timedelta(minutes=10),
                )
                try:
                    send_mail(
                        'CareStratum: Password Reset Code',
                        f'Your password reset OTP is {otp}. It expires in 10 minutes.',
                        settings.DEFAULT_FROM_EMAIL,
                        [email], fail_silently=True,
                    )
                except Exception:
                    pass
                request.session['reset_user_id'] = user.LOGIN_ID
                request.session['reset_email'] = email
                messages.success(request, f'OTP sent to {email}.')
                return redirect('password_reset_verify')
            messages.error(request, 'No account with that email.')
    else:
        form = PasswordResetRequestForm()
    return render(request, 'auth/password-reset.html', {'form': form})


def password_reset_resend(request):
    user_id = request.session.get('reset_user_id')
    if user_id:
        try:
            user = Login.objects.get(pk=user_id)
            otp = f"{random.randint(100000, 999999)}"
            PasswordResetOTP.objects.create(
                user=user, otp_code=otp,
                expires_at=timezone.now() + timedelta(minutes=10),
            )
            try:
                send_mail('CareStratum: Resent OTP',
                          f'Your new password reset OTP is {otp}.',
                          settings.DEFAULT_FROM_EMAIL,
                          [user.email], fail_silently=True)
            except Exception:
                pass
            messages.success(request, 'OTP resent.')
        except Login.DoesNotExist:
            pass
    return redirect('password_reset_verify')


def password_reset_verify(request):
    if not request.session.get('reset_user_id'):
        return redirect('password_reset_request')
    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            user_id = request.session['reset_user_id']
            entry = PasswordResetOTP.objects.filter(user_id=user_id, otp_code=otp).order_by('-created_at').first()
            if entry and entry.is_valid():
                request.session['reset_otp_id'] = entry.pk
                return redirect('password_reset_new')
            messages.error(request, 'Invalid or expired OTP.')
    else:
        form = OTPVerifyForm()
    return render(request, 'auth/password-reset-verify.html', {'form': form, 'email': request.session.get('reset_email', '')})


def password_reset_new(request):
    if not request.session.get('reset_otp_id'):
        return redirect('password_reset_request')
    if request.method == 'POST':
        form = NewPasswordForm(request.POST)
        if form.is_valid():
            otp_entry = PasswordResetOTP.objects.get(pk=request.session['reset_otp_id'])
            user = otp_entry.user
            user.set_password(form.cleaned_data['password'])
            user.save()
            otp_entry.is_used = True
            otp_entry.save()
            for k in ('reset_user_id', 'reset_email', 'reset_otp_id'):
                request.session.pop(k, None)
            messages.success(request, 'Password updated! Please login.')
            return redirect(_login_redirect_for(user.user_type))
    else:
        form = NewPasswordForm()
    return render(request, 'auth/password-reset-new.html', {'form': form})


# ── Logout ───────────────────────────────────────────────
def logout_view(request):
    request.session.flush()
    messages.success(request, 'You have been logged out.')
    return redirect('home')


# ── 404 handler ──────────────────────────────────────────
def page_not_found(request, exception=None):
    return render(request, 'errors/404.html', status=404)


# ── helpers ──────────────────────────────────────────────
def _set_session(request, user: Login):
    request.session['user_id'] = user.LOGIN_ID
    request.session['user_type'] = user.user_type
    request.session['user_email'] = user.email
    if user.user_type == 'patient':
        request.session['user_name'] = user.patient.patient_name
    elif user.user_type == 'doctor':
        request.session['user_name'] = user.doctor.doctor_name
    else:
        request.session['user_name'] = user.username


def _login_redirect_for(user_type):
    return {'patient': 'patient_login', 'doctor': 'doctor_login', 'admin': 'admin_login'}.get(user_type, 'home')
