"""Role-based session-auth decorators."""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from accounts.models import Login


def _get_user(request):
    uid = request.session.get('user_id')
    if not uid:
        return None
    try:
        return Login.objects.get(pk=uid, is_active=True)
    except Login.DoesNotExist:
        return None


def login_required_session(view):
    @wraps(view)
    def _wrap(request, *a, **kw):
        if not request.session.get('user_id'):
            messages.error(request, 'Please login to continue.')
            return redirect('home')
        return view(request, *a, **kw)
    return _wrap


def patient_required(view):
    @wraps(view)
    def _wrap(request, *a, **kw):
        user = _get_user(request)
        if not user or user.user_type != 'patient':
            messages.error(request, 'Patient login required.')
            return redirect('patient_login')
        return view(request, *a, **kw)
    return _wrap


def doctor_required(view):
    @wraps(view)
    def _wrap(request, *a, **kw):
        user = _get_user(request)
        if not user or user.user_type != 'doctor':
            messages.error(request, 'Doctor login required.')
            return redirect('doctor_login')
        # approval gate
        try:
            doctor = user.doctor
        except Exception:
            messages.error(request, 'Doctor profile missing.')
            return redirect('doctor_login')
        if doctor.approval_status != 'approved':
            request.doctor_pending = True
        return view(request, *a, **kw)
    return _wrap


def admin_required(view):
    @wraps(view)
    def _wrap(request, *a, **kw):
        user = _get_user(request)
        if not user or user.user_type != 'admin':
            messages.error(request, 'Admin login required.')
            return redirect('admin_login')
        return view(request, *a, **kw)
    return _wrap
