"""Admin views — dashboard, departments, doctor approval, patients, complaints, feedback."""
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum
from django.core.mail import send_mail
from django.conf import settings

from accounts.decorators import admin_required
from .models import Department
from .forms import DepartmentForm, ComplaintReplyForm
from doctors.models import Doctor
from patients.models import Patient
from appointments.models import Appointment
from payments.models import Payment
from complaints.models import Complaint
from feedback.models import Feedback


@admin_required
def dashboard(request):
    today = timezone.localdate()
    ctx = {
        'kpi': {
            'total_doctors': Doctor.objects.filter(approval_status='approved').count(),
            'total_patients': Patient.objects.count(),
            'today_appointments': Appointment.objects.filter(appointment_date__date=today).count(),
            'total_revenue': Payment.objects.filter(status='paid').aggregate(s=Sum('amount'))['s'] or 0,
            'pending_doctors': Doctor.objects.filter(approval_status='pending').count(),
            'complaints': Complaint.objects.filter(status='pending').count(),
        },
        'departments_count': Department.objects.count(),
    }
    # Monthly appointments by department
    by_dept = (Appointment.objects.values('DOCTOR_ID__department')
               .annotate(c=Count('APPOINTMENT_ID')).order_by('-c')[:8])
    ctx['chart_dept'] = {
        'labels': [d['DOCTOR_ID__department'] for d in by_dept],
        'data': [d['c'] for d in by_dept],
    }
    # Doctor status doughnut
    ctx['chart_status'] = {
        'labels': ['Approved', 'Pending', 'Rejected'],
        'data': [
            Doctor.objects.filter(approval_status='approved').count(),
            Doctor.objects.filter(approval_status='pending').count(),
            Doctor.objects.filter(approval_status='rejected').count(),
        ],
    }
    # Patient registrations last 6 months
    months_labels, months_data = [], []
    for i in range(5, -1, -1):
        d = (today.replace(day=1) - timedelta(days=30 * i))
        m_start = d.replace(day=1)
        if d.month == 12:
            m_end = d.replace(year=d.year + 1, month=1, day=1)
        else:
            m_end = d.replace(month=d.month + 1, day=1)
        months_labels.append(m_start.strftime('%b'))
        months_data.append(Patient.objects.filter(created_at__date__gte=m_start, created_at__date__lt=m_end).count())
    ctx['chart_patients'] = {'labels': months_labels, 'data': months_data}
    # Revenue by month
    rev_data = []
    for i in range(5, -1, -1):
        d = (today.replace(day=1) - timedelta(days=30 * i))
        m_start = d.replace(day=1)
        if d.month == 12:
            m_end = d.replace(year=d.year + 1, month=1, day=1)
        else:
            m_end = d.replace(month=d.month + 1, day=1)
        rev_data.append(float(Payment.objects.filter(status='paid', payment_date__gte=m_start, payment_date__lt=m_end).aggregate(s=Sum('amount'))['s'] or 0))
    ctx['chart_revenue'] = {'labels': months_labels, 'data': rev_data}

    ctx['recent_appointments'] = Appointment.objects.select_related('PATIENT_ID', 'DOCTOR_ID').order_by('-created_at')[:8]
    return render(request, 'admin/dashboard.html', ctx)


# ── Departments ──────────────────────────────────────────
@admin_required
def departments(request):
    qs = Department.objects.all()
    rows = []
    for d in qs:
        rows.append({
            'obj': d,
            'patient_count': Appointment.objects.filter(DOCTOR_ID__department=d.name).values('PATIENT_ID').distinct().count(),
            'head': Doctor.objects.filter(department=d.name, approval_status='approved').order_by('-rating').first(),
        })
    return render(request, 'admin/departments.html', {'rows': rows, 'form': DepartmentForm()})


@admin_required
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added.')
            return redirect('admin_departments')
        messages.error(request, 'Please correct the errors.')
    return redirect('admin_departments')


@admin_required
def department_edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=dept)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated.')
        else:
            messages.error(request, 'Please correct the errors.')
    return redirect('admin_departments')


@admin_required
def department_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        dept.delete()
        messages.success(request, 'Department deleted.')
    return redirect('admin_departments')


# ── Doctors approval ─────────────────────────────────────
@admin_required
def doctors_pending(request):
    status_filter = request.GET.get('status', 'all')
    qs = Doctor.objects.select_related('LOGIN_ID').all()
    if status_filter in ('pending', 'approved', 'rejected'):
        qs = qs.filter(approval_status=status_filter)
    return render(request, 'admin/doctors-pending.html', {
        'doctors': qs,
        'status_filter': status_filter,
        'counts': {
            'all': Doctor.objects.count(),
            'pending': Doctor.objects.filter(approval_status='pending').count(),
            'approved': Doctor.objects.filter(approval_status='approved').count(),
            'rejected': Doctor.objects.filter(approval_status='rejected').count(),
        },
    })


def _email_doctor(doc, subject, body):
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [doc.LOGIN_ID.email], fail_silently=True)
    except Exception:
        pass


@admin_required
def doctor_approve(request, pk):
    doc = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doc.approval_status = 'approved'
        doc.rejection_reason = ''
        doc.save()
        _email_doctor(doc, 'CareStratum: Account Approved',
                      f'Hello Dr. {doc.doctor_name}, your CareStratum doctor account has been approved.')
        messages.success(request, f'Dr. {doc.doctor_name} approved.')
    return redirect('admin_doctors_pending')


@admin_required
def doctor_reject(request, pk):
    doc = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        doc.approval_status = 'rejected'
        doc.rejection_reason = reason
        doc.save()
        _email_doctor(doc, 'CareStratum: Account Rejected',
                      f'Hello Dr. {doc.doctor_name}, your account has been rejected. Reason: {reason}')
        messages.success(request, f'Dr. {doc.doctor_name} rejected.')
    return redirect('admin_doctors_pending')


@admin_required
def doctors_approved(request):
    qs = Doctor.objects.filter(approval_status='approved').select_related('LOGIN_ID')
    return render(request, 'admin/doctors-approved.html', {'doctors': qs})


@admin_required
def doctor_revoke(request, pk):
    doc = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doc.approval_status = 'rejected'
        doc.rejection_reason = 'Revoked by admin'
        doc.save()
        messages.success(request, f'Approval revoked for Dr. {doc.doctor_name}.')
    return redirect('admin_doctors_approved')


# ── Patients ─────────────────────────────────────────────
@admin_required
def patients(request):
    qs = Patient.objects.select_related('LOGIN_ID').all()
    return render(request, 'admin/patients.html', {'patients': qs})


# ── Complaints ───────────────────────────────────────────
@admin_required
def complaints(request):
    status_filter = request.GET.get('status', 'all')
    qs = Complaint.objects.select_related('PATIENT_ID').all()
    if status_filter in ('pending', 'replied'):
        qs = qs.filter(status=status_filter)
    return render(request, 'admin/complaints.html', {
        'complaints': qs,
        'status_filter': status_filter,
        'counts': {
            'all': Complaint.objects.count(),
            'pending': Complaint.objects.filter(status='pending').count(),
            'replied': Complaint.objects.filter(status='replied').count(),
        },
    })


@admin_required
def complaint_reply(request, pk):
    c = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        form = ComplaintReplyForm(request.POST)
        if form.is_valid():
            c.reply_text = form.cleaned_data['reply_text']
            c.status = 'replied'
            c.save()
            messages.success(request, 'Reply sent.')
    return redirect('admin_complaints')


# ── Feedback ─────────────────────────────────────────────
@admin_required
def feedbacks(request):
    qs = Feedback.objects.select_related('PATIENT_ID').all()
    summary = {
        'total': qs.count(),
        'recent': qs.first(),
        'happy': qs.filter(emoji_rating__in=['happy', 'love']).count(),
        'neutral': qs.filter(emoji_rating='neutral').count(),
        'sad': qs.filter(emoji_rating__in=['sad', 'angry']).count(),
    }
    return render(request, 'admin/feedback.html', {'feedbacks': qs, 'summary': summary})
