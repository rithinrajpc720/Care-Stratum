from django import forms
from .models import Doctor
from appointments.models import Schedule
from ehr.models import EHealthRecord
from prescriptions.models import Prescription


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['doctor_name', 'department', 'specialization', 'consultation_fee', 'bio']
        widgets = {
            'doctor_name': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'maxlength': 200}),
        }


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['available_date', 'start_time', 'end_time']
        widgets = {
            'available_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }

    def clean(self):
        cd = super().clean()
        if cd.get('start_time') and cd.get('end_time') and cd['start_time'] >= cd['end_time']:
            raise forms.ValidationError('End time must be after start time.')
        return cd


class EHRForm(forms.ModelForm):
    class Meta:
        model = EHealthRecord
        fields = ['diagnosis', 'observations', 'lab_results', 'notes']
        widgets = {
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'lab_results': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
