"""Doctor views: dashboard, profile, schedule, appointments, EHR, prescriptions, billing, reports, reviews."""
from datetime import timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum, Q
from django.db import transaction

from accounts.decorators import doctor_required
from accounts.models import Login
from .models import Doctor
from .forms import DoctorProfileForm, ScheduleForm, EHRForm
from appointments.models import Schedule, Appointment
from patients.models import Patient
from ehr.models import EHealthRecord
from prescriptions.models import Prescription, PrescriptionDrug
from billing.models import Bill, BillItem
from payments.models import Payment
from reviews.models import Review


def _doctor(request):
    return Doctor.objects.get(LOGIN_ID_id=request.session['user_id'])


@doctor_required
def dashboard(request):
    doc = _doctor(request)
    if doc.approval_status != 'approved':
        return render(request, 'doctor/dashboard.html', {'doctor': doc, 'pending_approval': True})

    today = timezone.localdate()
    appts = Appointment.objects.filter(DOCTOR_ID=doc)
    completed = appts.filter(status='completed')

    # KPIs
    kpi = {
        'today_appointments': appts.filter(appointment_date__date=today).count(),
        'total_patients': appts.values('PATIENT_ID').distinct().count(),
        'completed_consultations': completed.count(),
        'pending': appts.filter(status__in=['scheduled', 'in_consultation']).count(),
        'revenue_month': float(Payment.objects.filter(BILL_ID__APPOINTMENT_ID__DOCTOR_ID=doc, status='paid', payment_date__year=today.year, payment_date__month=today.month).aggregate(s=Sum('amount'))['s'] or 0),
        'rating': doc.rating or 0,
    }

    # Today timeline
    today_schedule = appts.filter(appointment_date__date=today).order_by('appointment_date')

    # Monthly revenue last 6 months
    months_labels, rev_data = [], []
    for i in range(5, -1, -1):
        d = today.replace(day=1) - timedelta(days=30 * i)
        m_start = d.replace(day=1)
        if d.month == 12:
            m_end = d.replace(year=d.year + 1, month=1, day=1)
        else:
            m_end = d.replace(month=d.month + 1, day=1)
        months_labels.append(m_start.strftime('%b'))
        rev_data.append(float(Payment.objects.filter(BILL_ID__APPOINTMENT_ID__DOCTOR_ID=doc, status='paid', payment_date__gte=m_start, payment_date__lt=m_end).aggregate(s=Sum('amount'))['s'] or 0))

    recent_reviews = Review.objects.filter(DOCTOR_ID=doc).select_related('PATIENT_ID')[:3]

    return render(request, 'doctor/dashboard.html', {
        'doctor': doc, 'kpi': kpi, 'today_schedule': today_schedule,
        'chart_revenue': {'labels': months_labels, 'data': rev_data},
        'recent_reviews': recent_reviews, 'pending_approval': False,
    })


@doctor_required
def profile(request):
    doc = _doctor(request)
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST, instance=doc)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('doctor_profile')
    else:
        form = DoctorProfileForm(instance=doc)
    return render(request, 'doctor/profile.html', {'doctor': doc, 'form': form})


@doctor_required
def schedule(request):
    doc = _doctor(request)
    schedules = Schedule.objects.filter(DOCTOR_ID=doc).order_by('available_date', 'start_time')
    events = [{
        'id': s.SCHEDULE_ID,
        'title': f"{s.start_time.strftime('%H:%M')}-{s.end_time.strftime('%H:%M')}",
        'start': f"{s.available_date.isoformat()}T{s.start_time.isoformat()}",
        'end': f"{s.available_date.isoformat()}T{s.end_time.isoformat()}",
        'color': '#9CA3AF' if s.is_booked else '#00796B',
    } for s in schedules]
    return render(request, 'doctor/schedule.html', {
        'doctor': doc, 'schedules': schedules, 'events': events, 'form': ScheduleForm(),
    })


@doctor_required
def schedule_add(request):
    if request.method == 'POST':
        form = ScheduleForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.DOCTOR_ID = _doctor(request)
            if s.available_date < timezone.localdate():
                messages.error(request, 'Cannot create schedule for a past date.')
            else:
                s.save()
                messages.success(request, 'Slot created.')
        else:
            messages.error(request, 'Please correct the form.')
    return redirect('doctor_schedule')


@doctor_required
def schedule_edit(request, pk):
    s = get_object_or_404(Schedule, pk=pk, DOCTOR_ID=_doctor(request))
    if request.method == 'POST':
        form = ScheduleForm(request.POST, instance=s)
        if form.is_valid() and not s.is_booked:
            form.save()
            messages.success(request, 'Slot updated.')
        else:
            messages.error(request, 'Cannot edit booked slot or invalid data.')
    return redirect('doctor_schedule')


@doctor_required
def schedule_delete(request, pk):
    s = get_object_or_404(Schedule, pk=pk, DOCTOR_ID=_doctor(request))
    if request.method == 'POST':
        if s.is_booked:
            messages.error(request, 'Cannot delete a booked slot.')
        else:
            s.delete()
            messages.success(request, 'Slot deleted.')
    return redirect('doctor_schedule')


@doctor_required
def appointments(request):
    doc = _doctor(request)
    status_filter = request.GET.get('status', 'all')
    qs = Appointment.objects.filter(DOCTOR_ID=doc).select_related('PATIENT_ID').order_by('-appointment_date')
    if status_filter != 'all':
        qs = qs.filter(status=status_filter)
    counts = {
        'all': Appointment.objects.filter(DOCTOR_ID=doc).count(),
        'scheduled': Appointment.objects.filter(DOCTOR_ID=doc, status='scheduled').count(),
        'in_consultation': Appointment.objects.filter(DOCTOR_ID=doc, status='in_consultation').count(),
        'completed': Appointment.objects.filter(DOCTOR_ID=doc, status='completed').count(),
        'cancelled': Appointment.objects.filter(DOCTOR_ID=doc, status='cancelled').count(),
    }
    return render(request, 'doctor/appointments.html', {
        'appointments': qs, 'status_filter': status_filter, 'counts': counts, 'doctor': doc,
    })


@doctor_required
def appointment_update_status(request, pk):
    doc = _doctor(request)
    appt = get_object_or_404(Appointment, pk=pk, DOCTOR_ID=doc)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        notes = request.POST.get('consultation_notes', '').strip()
        order = ['scheduled', 'in_consultation', 'completed']
        if new_status in order and order.index(new_status) >= order.index(appt.status):
            appt.status = new_status
            if notes:
                appt.consultation_notes = notes
            appt.save()
            # auto bill on completion
            if new_status == 'completed' and not hasattr(appt, 'bill'):
                with transaction.atomic():
                    bill = Bill.objects.create(
                        PATIENT_ID=appt.PATIENT_ID,
                        APPOINTMENT_ID=appt,
                        total_amount=Decimal(doc.consultation_fee),
                    )
                    BillItem.objects.create(BILL_ID=bill, description='Consultation Fee', amount=Decimal(doc.consultation_fee))
                    Payment.objects.create(PATIENT_ID=appt.PATIENT_ID, BILL_ID=bill, amount=bill.total_amount, status='pending')
            messages.success(request, f'Appointment updated to {appt.status_label}.')
        else:
            messages.error(request, 'Cannot move backward in lifecycle.')
    return redirect('doctor_appointments')


# ── EHR ──────────────────────────────────────────────────
@doctor_required
def ehr_list(request):
    doc = _doctor(request)
    q = request.GET.get('q', '').strip()
    patient_ids = Appointment.objects.filter(DOCTOR_ID=doc).values_list('PATIENT_ID', flat=True).distinct()
    patients = Patient.objects.filter(PATIENT_ID__in=patient_ids)
    if q:
        patients = patients.filter(Q(patient_name__icontains=q) | Q(patient_email__icontains=q))
    return render(request, 'doctor/ehr.html', {'patients': patients, 'q': q, 'doctor': doc})


@doctor_required
def ehr_detail(request, patient_id):
    doc = _doctor(request)
    patient = get_object_or_404(Patient, pk=patient_id)
    ehrs = EHealthRecord.objects.filter(PATIENT_ID=patient).select_related('DOCTOR_ID', 'APPOINTMENT_ID').order_by('-created_at')
    completed_appts = Appointment.objects.filter(PATIENT_ID=patient, DOCTOR_ID=doc, status='completed').exclude(ehr__isnull=False)
    return render(request, 'doctor/ehr-detail.html', {
        'patient': patient, 'ehrs': ehrs, 'doctor': doc, 'completed_appts': completed_appts,
    })


@doctor_required
def ehr_add(request, appointment_id):
    doc = _doctor(request)
    appt = get_object_or_404(Appointment, pk=appointment_id, DOCTOR_ID=doc, status='completed')
    if hasattr(appt, 'ehr'):
        messages.error(request, 'EHR already exists for this appointment.')
        return redirect('doctor_ehr_detail', patient_id=appt.PATIENT_ID_id)
    if request.method == 'POST':
        form = EHRForm(request.POST)
        if form.is_valid():
            ehr = form.save(commit=False)
            ehr.PATIENT_ID = appt.PATIENT_ID
            ehr.DOCTOR_ID = doc
            ehr.APPOINTMENT_ID = appt
            ehr.save()
            messages.success(request, 'EHR record created.')
            return redirect('doctor_ehr_detail', patient_id=appt.PATIENT_ID_id)
    return redirect('doctor_ehr_detail', patient_id=appt.PATIENT_ID_id)


@doctor_required
def ehr_edit(request, pk):
    doc = _doctor(request)
    ehr = get_object_or_404(EHealthRecord, pk=pk, DOCTOR_ID=doc)
    if request.method == 'POST':
        form = EHRForm(request.POST, instance=ehr)
        if form.is_valid():
            form.save()
            messages.success(request, 'EHR updated.')
    return redirect('doctor_ehr_detail', patient_id=ehr.PATIENT_ID_id)


# ── Prescriptions ────────────────────────────────────────
@doctor_required
def prescriptions_list(request):
    doc = _doctor(request)
    prescriptions = Prescription.objects.filter(DOCTOR_ID=doc).select_related('PATIENT_ID', 'APPOINTMENT_ID').prefetch_related('drugs').order_by('-created_at')
    eligible_appts = Appointment.objects.filter(DOCTOR_ID=doc, status='completed').exclude(prescription__isnull=False)
    return render(request, 'doctor/prescriptions.html', {
        'prescriptions': prescriptions, 'eligible_appts': eligible_appts, 'doctor': doc,
    })


@doctor_required
def prescription_add(request, appointment_id):
    doc = _doctor(request)
    appt = get_object_or_404(Appointment, pk=appointment_id, DOCTOR_ID=doc, status='completed')
    if hasattr(appt, 'prescription'):
        messages.error(request, 'Prescription already exists.')
        return redirect('doctor_prescriptions')
    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        drug_names = request.POST.getlist('drug_name')
        dosages = request.POST.getlist('dosage')
        frequencies = request.POST.getlist('frequency')
        durations = request.POST.getlist('duration')
        instructions_list = request.POST.getlist('instructions')
        if not drug_names:
            messages.error(request, 'At least one drug is required.')
            return redirect('doctor_prescriptions')
        with transaction.atomic():
            p = Prescription.objects.create(
                PATIENT_ID=appt.PATIENT_ID,
                DOCTOR_ID=doc,
                APPOINTMENT_ID=appt,
                notes=notes,
            )
            for i, name in enumerate(drug_names):
                if name.strip():
                    PrescriptionDrug.objects.create(
                        PRESCRIPTION_ID=p,
                        drug_name=name,
                        dosage=dosages[i] if i < len(dosages) else '',
                        frequency=frequencies[i] if i < len(frequencies) else '',
                        duration=durations[i] if i < len(durations) else '',
                        instructions=instructions_list[i] if i < len(instructions_list) else '',
                    )
        messages.success(request, 'Prescription created.')
    return redirect('doctor_prescriptions')


# ── Billing ──────────────────────────────────────────────
@doctor_required
def billing_view(request):
    doc = _doctor(request)
    bills = Bill.objects.filter(APPOINTMENT_ID__DOCTOR_ID=doc).select_related('PATIENT_ID', 'APPOINTMENT_ID', 'payment').prefetch_related('items').order_by('-created_at')
    summary = {
        'total_billed': float(bills.aggregate(s=Sum('total_amount'))['s'] or 0),
        'paid': float(Payment.objects.filter(BILL_ID__APPOINTMENT_ID__DOCTOR_ID=doc, status='paid').aggregate(s=Sum('amount'))['s'] or 0),
        'pending': float(Payment.objects.filter(BILL_ID__APPOINTMENT_ID__DOCTOR_ID=doc, status='pending').aggregate(s=Sum('amount'))['s'] or 0),
    }
    return render(request, 'doctor/billing.html', {'bills': bills, 'summary': summary, 'doctor': doc})


@doctor_required
def bill_add_item(request, bill_id):
    doc = _doctor(request)
    bill = get_object_or_404(Bill, pk=bill_id, APPOINTMENT_ID__DOCTOR_ID=doc)
    if request.method == 'POST':
        desc = request.POST.get('description', '').strip()
        amount = request.POST.get('amount', '0')
        try:
            BillItem.objects.create(BILL_ID=bill, description=desc, amount=Decimal(amount))
            bill.recompute_total()
            if hasattr(bill, 'payment') and bill.payment.status == 'pending':
                bill.payment.amount = bill.total_amount
                bill.payment.save()
            messages.success(request, 'Bill item added.')
        except Exception as e:
            messages.error(request, f'Invalid item: {e}')
    return redirect('doctor_billing')


# ── Reports ──────────────────────────────────────────────
@doctor_required
def reports(request):
    doc = _doctor(request)
    today = timezone.localdate()
    start = request.GET.get('start')
    end = request.GET.get('end')
    qs = Appointment.objects.filter(DOCTOR_ID=doc)
    if start:
        qs = qs.filter(appointment_date__date__gte=start)
    if end:
        qs = qs.filter(appointment_date__date__lte=end)

    # appointments per day last 14 days
    labels, data = [], []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime('%d %b'))
        data.append(qs.filter(appointment_date__date=d).count())

    # status doughnut
    status_data = [
        qs.filter(status='scheduled').count(),
        qs.filter(status='in_consultation').count(),
        qs.filter(status='completed').count(),
        qs.filter(status='cancelled').count(),
    ]

    # revenue line last 6 months
    months_labels, rev_data = [], []
    for i in range(5, -1, -1):
        d = today.replace(day=1) - timedelta(days=30 * i)
        m_start = d.replace(day=1)
        if d.month == 12:
            m_end = d.replace(year=d.year + 1, month=1, day=1)
        else:
            m_end = d.replace(month=d.month + 1, day=1)
        months_labels.append(m_start.strftime('%b'))
        rev_data.append(float(Payment.objects.filter(BILL_ID__APPOINTMENT_ID__DOCTOR_ID=doc, status='paid', payment_date__gte=m_start, payment_date__lt=m_end).aggregate(s=Sum('amount'))['s'] or 0))

    # busiest weekday
    by_day = [0] * 7
    for a in qs:
        by_day[a.appointment_date.weekday()] += 1
    weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    return render(request, 'doctor/reports.html', {
        'doctor': doc,
        'chart_appts': {'labels': labels, 'data': data},
        'chart_status': {'labels': ['Scheduled', 'In Consultation', 'Completed', 'Cancelled'], 'data': status_data},
        'chart_revenue': {'labels': months_labels, 'data': rev_data},
        'chart_busiest': {'labels': weekdays, 'data': by_day},
        'start': start or '', 'end': end or '',
    })


@doctor_required
def reviews(request):
    doc = _doctor(request)
    rs = Review.objects.filter(DOCTOR_ID=doc).select_related('PATIENT_ID').order_by('-review_date')
    breakdown = {i: rs.filter(rating=i).count() for i in range(1, 6)}
    total = rs.count() or 1
    breakdown_pct = {i: round((breakdown[i] / total) * 100) for i in breakdown}
    return render(request, 'doctor/reviews.html', {
        'doctor': doc, 'reviews': rs,
        'avg_rating': round(doc.rating, 1),
        'total_reviews': rs.count(),
        'breakdown': breakdown, 'breakdown_pct': breakdown_pct,
    })


@doctor_required
def ai_assistant(request):
    return redirect('chatbot_index')
