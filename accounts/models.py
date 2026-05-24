"""accounts app models — central Login & PasswordResetOTP."""
from django.db import models
from django.utils import timezone
import hashlib


class Login(models.Model):
    USER_TYPE_CHOICES = [
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
    ]

    LOGIN_ID = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50, unique=True)
    user_password = models.CharField(max_length=255)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    email = models.EmailField(unique=True)
    user_phone = models.CharField(max_length=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'login'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} ({self.user_type})"

    @staticmethod
    def hash_password(raw):
        return hashlib.sha256(raw.encode('utf-8')).hexdigest()

    def set_password(self, raw):
        self.user_password = self.hash_password(raw)

    def check_password(self, raw):
        return self.user_password == self.hash_password(raw)


class PasswordResetOTP(models.Model):
    user = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='reset_otps')
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = 'password_reset_otp'
        ordering = ['-created_at']

    def is_valid(self):
        return (not self.is_used) and timezone.now() < self.expires_at
