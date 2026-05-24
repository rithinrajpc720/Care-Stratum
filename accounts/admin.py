from django.contrib import admin
from .models import Login, PasswordResetOTP


@admin.register(Login)
class LoginAdmin(admin.ModelAdmin):
    list_display = ('LOGIN_ID', 'username', 'user_type', 'email', 'is_active', 'created_at')
    list_filter = ('user_type', 'is_active')
    search_fields = ('username', 'email')


@admin.register(PasswordResetOTP)
class PasswordResetOTPAdmin(admin.ModelAdmin):
    list_display = ('user', 'otp_code', 'created_at', 'expires_at', 'is_used')
    list_filter = ('is_used',)
