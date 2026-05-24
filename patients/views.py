"""Patient views: dashboard, profile, find doctors, book, appointments, EHR, prescriptions, payments, reviews, complaints, feedback."""
from datetime import timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.db.models import Q, Count, Sum

from accounts.decorators import patient_required
from .models import Patient
from .forms import PatientProfileForm, ReviewForm, ComplaintForm, FeedbackForm
from doctors.models import Doctor
from appointments.models import Schedule, Appointment
from ehr.models import EHealthRecord
from prescriptions.models import Prescription
from billing.models import Bill
from payments.models import Payment
from reviews.models import Review
from complaints.models import Complaint
from feedback.models import Feedback
from admin_panel.models import Department


def _patient(request):
    return Patient.objects.get(LOGIN_ID_id=request.session['user_id'])


@patient_required
def dashboard(request):
    p = _patient(request)
    appts = Appointment.objects.filter(PATIENT_ID=p)
    kpi = {
        'upcoming': appts.filter(status='scheduled', appointment_date__gte=timezone.now()).count(),
        'completed': appts.filter(status='completed').count(),
        'total_paid': float(Payment.objects.filter(PATIENT_ID=p, status='paid').aggregate(s=Sum('amount'))['s'] or 0),
        'reviews': Review.objects.filter(PATIENT_ID=p).count(),
    }
    upcoming = appts.filter(status__in=['scheduled', 'in_consultation']).select_related('DOCTOR_ID').order_by('appointment_date')[:5]
    recent_ehr = EHealthRecord.objects.filter(PATIENT_ID=p).select_related('DOCTOR_ID').order_by('-created_at')[:3]
    health_tips = [
        {'icon': 'bi-droplet-fill', 'tip': 'Drink at least 8 glasses of water daily to stay hydrated.'},
        {'icon': 'bi-moon-fill', 'tip': 'Aim for 7-9 hours of quality sleep every night.'},
        {'icon': 'bi-heart-pulse-fill', 'tip': 'Engage in 30 minutes of moderate exercise five days a week.'},
        {'icon': 'bi-apple', 'tip': 'Include a variety of fruits and vegetables in every meal.'},
    ]
    return render(request, 'patient/dashboard.html', {
        'patient': p, 'kpi': kpi, 'upcoming': upcoming, 'recent_ehr': recent_ehr, 'health_tips': health_tips,
    })


@patient_required
def profile(request):
    p = _patient(request)
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=p)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('patient_profile')
    else:
        form = PatientProfileForm(instance=p)
    return render(request, 'patient/profile.html', {'patient': p, 'form': form})


@patient_required
def find_doctors(request):
    p = _patient(request)
    qs = Doctor.objects.filter(approval_status='approved')
    q = request.GET.get('q', '').strip()
    department = request.GET.get('department', '')
    specialization = request.GET.get('specialization', '')
    fee_max = request.GET.get('fee_max', '')
    sort = request.GET.get('sort', '-rating')
    if q:
        qs = qs.filter(Q(doctor_name__icontains=q) | Q(specialization__icontains=q))
    if department:
        qs = qs.filter(department=department)
    if specialization:
        qs = qs.filter(specialization__icontains=specialization)
    if fee_max:
        try:
            qs = qs.filter(consultation_fee__lte=int(fee_max))
        except ValueError:
            pass
    qs = qs.order_by(sort if sort in ['-rating', 'consultation_fee', '-consultation_fee', 'doctor_name'] else '-rating')

    today = timezone.localdate()
    available_today_ids = set(Schedule.objects.filter(available_date=today, is_booked=False).values_list('DOCTOR_ID', flat=True))
    doctor_list = []
    for d in qs:
        doctor_list.append({'doc': d, 'available_today': d.DOCTOR_ID in available_today_ids})
    departments = Department.objects.all()
    return render(request, 'patient/find-doctors.html', {
        'patient': p, 'doctor_list': doctor_list, 'departments': departments,
        'q': q, 'department': department, 'specialization': specialization, 'fee_max': fee_max, 'sort': sort,
    })


@patient_required
def doctor_slots(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id, approval_status='approved')
    today = timezone.localdate()
    slots = Schedule.objects.filter(DOCTOR_ID=doctor, is_booked=False, available_date__gte=today).order_by('available_date', 'start_time')
    data = [{
        'id': s.SCHEDULE_ID,
        'date': s.available_date.isoformat(),
        'start': s.start_time.strftime('%H:%M'),
        'end': s.end_time.strftime('%H:%M'),
    } for s in slots]
    return JsonResponse({'doctor_id': doctor.DOCTOR_ID, 'slots': data})


@patient_required
def book_appointment(request):
    p = _patient(request)
    doctor_id = request.GET.get('doctor') or request.POST.get('doctor_id')
    doctor = None
    if doctor_id:
        doctor = get_object_or_404(Doctor, pk=doctor_id, approval_status='approved')

    if request.method == 'POST':
        schedule_id = request.POST.get('schedule_id')
        complaint = request.POST.get('chief_complaint', '').strip()
        try:
            schedule = Schedule.objects.select_for_update().get(pk=schedule_id, is_booked=False)
        except Schedule.DoesNotExist:
            messages.error(request, 'That slot is no longer available.')
            return redirect('patient_find_doctors')
        with transaction.atomic():
            schedule.is_booked = True
            schedule.save()
            appt_dt = timezone.make_aware(
                timezone.datetime.combine(schedule.available_date, schedule.start_time)
            ) if timezone.is_naive(timezone.datetime.combine(schedule.available_date, schedule.start_time)) else timezone.datetime.combine(schedule.available_date, schedule.start_time)
            a = Appointment.objects.create(
                PATIENT_ID=p,
                DOCTOR_ID=schedule.DOCTOR_ID,
                SCHEDULE_ID=schedule,
                appointment_date=appt_dt,
                chief_complaint=complaint,
                status='scheduled',
            )
        messages.success(request, f'Appointment confirmed! ID: APT-{a.APPOINTMENT_ID:05d}')
        return redirect('patient_appointments')

    today = timezone.localdate()
    slots = []
    if doctor:
        slots = Schedule.objects.filter(DOCTOR_ID=doctor, is_booked=False, available_date__gte=today).order_by('available_date', 'start_time')
    return render(request, 'patient/book-appointment.html', {'patient': p, 'doctor': doctor, 'slots': slots})


@patient_required
def appointments(request):
    p = _patient(request)
    status_filter = request.GET.get('status', 'all')
    qs = Appointment.objects.filter(PATIENT_ID=p).select_related('DOCTOR_ID').order_by('-appointment_date')
    if status_filter != 'all':
        qs = qs.filter(status=status_filter)
    counts = {
        'all': Appointment.objects.filter(PATIENT_ID=p).count(),
        'scheduled': Appointment.objects.filter(PATIENT_ID=p, status='scheduled').count(),
        'in_consultation': Appointment.objects.filter(PATIENT_ID=p, status='in_consultation').count(),
        'completed': Appointment.objects.filter(PATIENT_ID=p, status='completed').count(),
        'cancelled': Appointment.objects.filter(PATIENT_ID=p, status='cancelled').count(),
    }
    return render(request, 'patient/appointments.html', {
        'patient': p, 'appointments': qs, 'status_filter': status_filter, 'counts': counts,
    })


@patient_required
def appointment_cancel(request, pk):
    p = _patient(request)
    appt = get_object_or_404(Appointment, pk=pk, PATIENT_ID=p)
    if request.method == 'POST':
        if appt.status != 'scheduled':
            messages.error(request, 'Only scheduled appointments can be cancelled.')
        else:
            with transaction.atomic():
                appt.status = 'cancelled'
                appt.cancellation_reason = request.POST.get('reason', '')[:255]
                appt.save()
                if appt.SCHEDULE_ID:
                    appt.SCHEDULE_ID.is_booked = False
                    appt.SCHEDULE_ID.save()
            messages.success(request, 'Appointment cancelled.')
    return redirect('patient_appointments')


@patient_required
def ehr(request):
    p = _patient(request)
    rs = EHealthRecord.objects.filter(PATIENT_ID=p).select_related('DOCTOR_ID').order_by('-created_at')
    return render(request, 'patient/ehr.html', {'patient': p, 'ehrs': rs})


@patient_required
def prescriptions(request):
    p = _patient(request)
    rs = Prescription.objects.filter(PATIENT_ID=p).select_related('DOCTOR_ID').prefetch_related('drugs').order_by('-created_at')
    return render(request, 'patient/prescriptions.html', {'patient': p, 'prescriptions': rs})


@patient_required
def payments(request):
    p = _patient(request)
    pending = Payment.objects.filter(PATIENT_ID=p, status='pending').select_related('BILL_ID', 'BILL_ID__APPOINTMENT_ID', 'BILL_ID__APPOINTMENT_ID__DOCTOR_ID').prefetch_related('BILL_ID__items')
    history = Payment.objects.filter(PATIENT_ID=p, status='paid').select_related('BILL_ID').prefetch_related('BILL_ID__items').order_by('-payment_date')
    return render(request, 'patient/payments.html', {'patient': p, 'pending': pending, 'history': history})


@patient_required
def payment_pay(request, pk):
    p = _patient(request)
    pay = get_object_or_404(Payment, pk=pk, PATIENT_ID=p, status='pending')
    if request.method == 'POST':
        import secrets
        pay.status = 'paid'
        pay.payment_date = timezone.localdate()
        pay.txn_reference = 'CSPAY-' + secrets.token_hex(6).upper()
        pay.save()
        messages.success(request, f'Payment successful. Ref: {pay.txn_reference}')
    return redirect('patient_payments')


@patient_required
def reviews(request):
    p = _patient(request)
    eligible = Appointment.objects.filter(PATIENT_ID=p, status='completed').exclude(review__isnull=False).select_related('DOCTOR_ID')
    my_reviews = Review.objects.filter(PATIENT_ID=p).select_related('DOCTOR_ID', 'APPOINTMENT_ID')
    return render(request, 'patient/reviews.html', {'patient': p, 'eligible': eligible, 'my_reviews': my_reviews})


@patient_required
def review_add(request, appointment_id):
    p = _patient(request)
    appt = get_object_or_404(Appointment, pk=appointment_id, PATIENT_ID=p, status='completed')
    if hasattr(appt, 'review') and appt.review:
        messages.error(request, 'You already reviewed this appointment.')
        return redirect('patient_reviews')
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            r = form.save(commit=False)
            r.PATIENT_ID = p
            r.DOCTOR_ID = appt.DOCTOR_ID
            r.APPOINTMENT_ID = appt
            r.save()
            messages.success(request, 'Review submitted.')
        else:
            messages.error(request, 'Please complete the review form.')
    return redirect('patient_reviews')


@patient_required
def review_edit(request, pk):
    p = _patient(request)
    r = get_object_or_404(Review, pk=pk, PATIENT_ID=p)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=r)
        if form.is_valid():
            form.save()
            messages.success(request, 'Review updated.')
    return redirect('patient_reviews')


@patient_required
def complaints(request):
    p = _patient(request)
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.PATIENT_ID = p
            c.save()
            messages.success(request, 'Complaint submitted.')
            return redirect('patient_complaints')
    qs = Complaint.objects.filter(PATIENT_ID=p)
    return render(request, 'patient/complaints.html', {'patient': p, 'complaints': qs, 'form': ComplaintForm()})


@patient_required
def feedback_view(request):
    p = _patient(request)
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.PATIENT_ID = p
            f.save()
            messages.success(request, 'Thank you for the feedback!')
            return redirect('patient_feedback')
    qs = Feedback.objects.filter(PATIENT_ID=p)
    return render(request, 'patient/feedback.html', {'patient': p, 'feedbacks': qs, 'form': FeedbackForm()})


@patient_required
def ai_assistant(request):
    return redirect('chatbot_index')
