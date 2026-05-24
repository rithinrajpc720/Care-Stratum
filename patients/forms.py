from django import forms
from .models import Patient
from reviews.models import Review
from complaints.models import Complaint
from feedback.models import Feedback


class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['patient_name', 'phone', 'blood_group', 'emergency_contact_name', 'emergency_contact_phone', 'address']
        widgets = {
            'patient_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.NumberInput(attrs={'class': 'form-control'}),
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'form-control'}),
            'emergency_contact_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'review_text']
        widgets = {
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
            'review_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'maxlength': 255}),
        }


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['complaint_text']
        widgets = {
            'complaint_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'maxlength': 500}),
        }


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['feedback_text', 'emoji_rating']
        widgets = {
            'feedback_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'maxlength': 1000}),
            'emoji_rating': forms.HiddenInput(),
        }
