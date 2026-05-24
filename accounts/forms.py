"""Forms for accounts app — registration, login, password reset."""
from django import forms
from accounts.models import Login
from patients.models import Patient
from doctors.models import Doctor


class PatientRegisterForm(forms.Form):
    full_name = forms.CharField(max_length=50)
    username = forms.CharField(max_length=50)
    email = forms.EmailField()
    password = forms.CharField(min_length=8, widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())
    phone = forms.CharField(max_length=15)
    date_of_birth = forms.DateField(required=False)
    blood_group = forms.ChoiceField(choices=[('', '— Select —')] + Patient.BLOOD_GROUPS, required=False)
    emergency_contact_name = forms.CharField(max_length=50, required=False)
    emergency_contact_phone = forms.CharField(max_length=15, required=False)
    address = forms.CharField(widget=forms.Textarea, required=False)

    def clean_username(self):
        u = self.cleaned_data['username'].strip().lower()
        if Login.objects.filter(username__iexact=u).exists():
            raise forms.ValidationError('Username already taken.')
        return u

    def clean_email(self):
        e = self.cleaned_data['email'].strip().lower()
        if Login.objects.filter(email__iexact=e).exists():
            raise forms.ValidationError('Email already registered.')
        return e

    def clean(self):
        cd = super().clean()
        if cd.get('password') != cd.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return cd


class DoctorRegisterForm(forms.Form):
    full_name = forms.CharField(max_length=50)
    username = forms.CharField(max_length=50)
    email = forms.EmailField()
    password = forms.CharField(min_length=8, widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())
    phone = forms.CharField(max_length=15)
    department = forms.CharField(max_length=50)
    specialization = forms.CharField(max_length=100)
    registration_number = forms.CharField(max_length=50)
    consultation_fee = forms.IntegerField(min_value=0)
    bio = forms.CharField(widget=forms.Textarea, max_length=200, required=False)

    def clean_username(self):
        u = self.cleaned_data['username'].strip().lower()
        if Login.objects.filter(username__iexact=u).exists():
            raise forms.ValidationError('Username already taken.')
        return u

    def clean_email(self):
        e = self.cleaned_data['email'].strip().lower()
        if Login.objects.filter(email__iexact=e).exists():
            raise forms.ValidationError('Email already registered.')
        return e

    def clean(self):
        cd = super().clean()
        if cd.get('password') != cd.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return cd


class LoginForm(forms.Form):
    username = forms.CharField(max_length=50)
    password = forms.CharField(widget=forms.PasswordInput())
    remember = forms.BooleanField(required=False)


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField()


class OTPVerifyForm(forms.Form):
    otp = forms.CharField(min_length=6, max_length=6)


class NewPasswordForm(forms.Form):
    password = forms.CharField(min_length=8, widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())

    def clean(self):
        cd = super().clean()
        if cd.get('password') != cd.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return cd
