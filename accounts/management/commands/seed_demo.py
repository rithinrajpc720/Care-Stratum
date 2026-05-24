"""Seed CareStratum with demo data: 1 admin, 8 departments, 2 doctors, 2 patients,
+ schedules, sample appointment, EHR, prescription, bill, payment & review."""
from datetime import timedelta, time, datetime
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction

from accounts.models import Login
from admin_panel.models import Department
from doctors.models import Doctor
from patients.models import Patient
from appointments.models import Schedule, Appointment
from ehr.models import EHealthRecord
from prescriptions.models import Prescription, PrescriptionDrug
from billing.models import Bill, BillItem
from payments.models import Payment
from reviews.models import Review


DEPARTMENTS = [
    ('Cardiology',     'bi-heart-pulse',     'Heart and circulatory care.'),
    ('Pediatrics',     'bi-emoji-smile',     "Children's health and wellness."),
    ('Neurology',      'bi-cpu',             'Brain, spine, and nervous system care.'),
    ('Orthopedics',    'bi-bandaid',         'Bones, joints, and muscle care.'),
    ('Radiology',      'bi-camera',          'Diagnostic imaging services.'),
    ('Oncology',       'bi-lungs',           'Cancer treatment and research.'),
    ('Dermatology',    'bi-droplet',         'Skin, hair, and nail care.'),
    ('ENT',            'bi-ear',             'Ear, nose, and throat services.'),
]


class Command(BaseCommand):
    help = 'Seed CareStratum with demo data.'

    @transaction.atomic
    def handle(self, *args, **options):
        # Departments
        for name, icon, desc in DEPARTMENTS:
            Department.objects.update_or_create(name=name, defaults={'icon': icon, 'description': desc})
        self.stdout.write(self.style.SUCCESS(f'Departments: {Department.objects.count()}'))

        # Admin
        admin, _ = Login.objects.get_or_create(
            username='admin',
            defaults={'user_type': 'admin', 'email': 'admin@carestratum.local', 'user_phone': '0000000000'},
        )
        admin.user_type = 'admin'
        admin.email = 'admin@carestratum.local'
        admin.set_password('admin123')
        admin.save()

        # Doctors
        doctors_data = [
            ('drvikram', 'vikram@carestratum.local', 'Vikram Sharma', 'Cardiology', 'Interventional Cardiology', 'MED-CARD-3142', 1200,
             'Senior cardiologist with 15+ years of experience in interventional cardiology.', 'approved'),
            ('drmeera', 'meera@carestratum.local', 'Meera Iyer', 'Pediatrics', 'Pediatric Care', 'MED-PED-2218', 800,
             'Friendly pediatrician focused on infant and adolescent care.', 'pending'),
        ]
        doctors = {}
        for un, em, name, dept, spec, regno, fee, bio, status in doctors_data:
            login, created = Login.objects.get_or_create(
                username=un,
                defaults={'user_type': 'doctor', 'email': em, 'user_phone': '9876543210'},
            )
            login.set_password('doctor123')
            login.user_type = 'doctor'
            login.email = em
            login.save()
            doc, _ = Doctor.objects.update_or_create(
                LOGIN_ID=login,
                defaults={
                    'doctor_name': name, 'department': dept, 'specialization': spec,
                    'registration_number': regno, 'consultation_fee': fee, 'bio': bio,
                    'approval_status': status,
                },
            )
            doctors[un] = doc

        # Patients
        patients_data = [
            ('anjali',  'anjali@carestratum.local', 'Anjali Mehta', 'A+',  9876500001),
            ('rahul',   'rahul@carestratum.local',  'Rahul Verma',  'O+',  9876500002),
        ]
        patients = {}
        for un, em, name, bg, phone in patients_data:
            login, _ = Login.objects.get_or_create(
                username=un,
                defaults={'user_type': 'patient', 'email': em, 'user_phone': str(phone)},
            )
            login.set_password('patient123')
            login.user_type = 'patient'
            login.email = em
            login.save()
            pat, _ = Patient.objects.update_or_create(
                LOGIN_ID=login,
                defaults={
                    'patient_name': name, 'patient_email': em, 'blood_group': bg, 'phone': phone,
                    'date_of_birth': timezone.localdate() - timedelta(days=365 * 30),
                    'address': '123 Wellness Way, Bengaluru', 'emergency_contact_name': 'Family',
                    'emergency_contact_phone': '9876543200',
                },
            )
            patients[un] = pat

        # Schedules + 1 sample completed appointment chain
        today = timezone.localdate()
        vikram = doctors['drvikram']
        # 5 future schedules
        for i in range(1, 6):
            d = today + timedelta(days=i)
            Schedule.objects.get_or_create(DOCTOR_ID=vikram, available_date=d, start_time=time(10, 0),
                                            end_time=time(10, 30), defaults={'is_booked': False})
            Schedule.objects.get_or_create(DOCTOR_ID=vikram, available_date=d, start_time=time(11, 0),
                                            end_time=time(11, 30), defaults={'is_booked': False})

        # Past completed appointment for Anjali w/ Vikram → bill, ehr, prescription, payment, review
        past_date = today - timedelta(days=7)
        sched, _ = Schedule.objects.get_or_create(
            DOCTOR_ID=vikram, available_date=past_date,
            start_time=time(9, 0), end_time=time(9, 30),
            defaults={'is_booked': True}
        )
        sched.is_booked = True
        sched.save()
        appt_dt = timezone.make_aware(datetime.combine(past_date, time(9, 0)))
        appt, created = Appointment.objects.get_or_create(
            SCHEDULE_ID=sched,
            defaults={
                'PATIENT_ID': patients['anjali'], 'DOCTOR_ID': vikram,
                'appointment_date': appt_dt, 'status': 'completed',
                'chief_complaint': 'Mild chest discomfort and palpitations during exercise.',
                'consultation_notes': 'Stable. Suggested ECG and review in 2 weeks.',
            },
        )
        if created or not hasattr(appt, 'ehr'):
            EHealthRecord.objects.get_or_create(
                APPOINTMENT_ID=appt,
                defaults={
                    'PATIENT_ID': patients['anjali'], 'DOCTOR_ID': vikram,
                    'diagnosis': 'Benign palpitations, no ischemic findings.',
                    'observations': 'Vitals stable. BP 124/80, HR 78.',
                    'lab_results': 'ECG: Normal sinus rhythm. Lipid panel: within normal range.',
                    'notes': 'Recommend lifestyle adjustments and stress management.',
                },
            )
        if created or not hasattr(appt, 'prescription'):
            p, _ = Prescription.objects.get_or_create(
                APPOINTMENT_ID=appt,
                defaults={
                    'PATIENT_ID': patients['anjali'], 'DOCTOR_ID': vikram,
                    'notes': 'Take medication after meals. Hydrate well.',
                },
            )
            PrescriptionDrug.objects.get_or_create(PRESCRIPTION_ID=p, drug_name='Metoprolol',
                                                   defaults={'dosage': '25 mg', 'frequency': 'BID',
                                                             'duration': '14 days', 'instructions': 'After breakfast and dinner.'})
            PrescriptionDrug.objects.get_or_create(PRESCRIPTION_ID=p, drug_name='Multivitamin',
                                                   defaults={'dosage': '1 tab', 'frequency': 'OD',
                                                             'duration': '30 days', 'instructions': 'After breakfast.'})
        if created or not hasattr(appt, 'bill'):
            bill, _ = Bill.objects.get_or_create(
                APPOINTMENT_ID=appt,
                defaults={'PATIENT_ID': patients['anjali'], 'total_amount': Decimal(vikram.consultation_fee)},
            )
            BillItem.objects.get_or_create(BILL_ID=bill, description='Consultation Fee',
                                            defaults={'amount': Decimal(vikram.consultation_fee)})
            BillItem.objects.get_or_create(BILL_ID=bill, description='ECG Test',
                                            defaults={'amount': Decimal('300')})
            bill.recompute_total()
            Payment.objects.get_or_create(
                BILL_ID=bill,
                defaults={'PATIENT_ID': patients['anjali'], 'amount': bill.total_amount, 'status': 'paid',
                          'payment_date': past_date, 'txn_reference': 'CSPAY-DEMO001'},
            )
        # Review
        Review.objects.get_or_create(
            APPOINTMENT_ID=appt,
            defaults={'PATIENT_ID': patients['anjali'], 'DOCTOR_ID': vikram, 'rating': 5,
                      'review_text': 'Excellent consultation, attentive and thorough.'},
        )

        # Pending appointment for Rahul -> Vikram
        future_sched = Schedule.objects.filter(DOCTOR_ID=vikram, is_booked=False).first()
        if future_sched:
            future_sched.is_booked = True
            future_sched.save()
            future_dt = timezone.make_aware(datetime.combine(future_sched.available_date, future_sched.start_time))
            Appointment.objects.get_or_create(
                SCHEDULE_ID=future_sched,
                defaults={
                    'PATIENT_ID': patients['rahul'], 'DOCTOR_ID': vikram,
                    'appointment_date': future_dt, 'status': 'scheduled',
                    'chief_complaint': 'Routine check-up.',
                },
            )

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
        self.stdout.write('───────────────────────────────────────────────')
        self.stdout.write('Login credentials:')
        self.stdout.write('  Admin:    admin / admin123')
        self.stdout.write('  Doctor:   drvikram / doctor123  (approved)')
        self.stdout.write('  Doctor:   drmeera  / doctor123  (pending — to test approval flow)')
        self.stdout.write('  Patient:  anjali / patient123')
        self.stdout.write('  Patient:  rahul  / patient123')
        self.stdout.write('───────────────────────────────────────────────')
