"""Inject session-based user info into all templates."""
from django.conf import settings


def session_user(request):
    return {
        'session_user_id': request.session.get('user_id'),
        'session_user_type': request.session.get('user_type'),
        'session_user_name': request.session.get('user_name'),
        'session_user_email': request.session.get('user_email'),
        'student_name': getattr(settings, 'CARESTRATUM_STUDENT_NAME', ''),
        'enrollment_no': getattr(settings, 'CARESTRATUM_ENROLLMENT_NO', ''),
    }
