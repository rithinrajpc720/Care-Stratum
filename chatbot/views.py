"""Chatbot views — Gemini-powered AI Assistant."""
import secrets
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.conf import settings

from accounts.decorators import login_required_session
from accounts.models import Login
from .models import ChatMessage

SYSTEM_INSTRUCTION = (
    "You are CareStratum's AI health assistant. Help patients understand platform features, "
    "explain medical terminology in simple words, guide users on appointment booking, EHR access, "
    "prescriptions, and billing. NEVER diagnose. Always say 'Consult your registered doctor.' "
    "Be empathetic, calm, professional, and concise."
)


def _gemini_reply(prompt: str, history: list) -> str:
    api_key = getattr(settings, 'GEMINI_API_KEY', '')
    if not api_key:
        return ("I'm currently running in offline demo mode (no Gemini API key configured). "
                "Please ask your administrator to set GEMINI_API_KEY in the .env file. "
                "In the meantime, you can still navigate the platform using the sidebar — "
                "and remember to consult your registered doctor for any medical concern.")
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name=getattr(settings, 'GEMINI_MODEL', 'gemini-1.5-flash'),
            system_instruction=SYSTEM_INSTRUCTION,
        )
        chat = model.start_chat(history=history)
        resp = chat.send_message(prompt)
        return getattr(resp, 'text', '').strip() or "I couldn't generate a response. Please try again."
    except Exception as e:
        return (f"AI service temporarily unavailable. ({e.__class__.__name__}). "
                "Please consult your registered doctor for medical concerns.")


@login_required_session
def index(request):
    user_id = request.session['user_id']
    sid = request.session.get('chat_session_id')
    if not sid:
        sid = secrets.token_hex(8)
        request.session['chat_session_id'] = sid
    history = ChatMessage.objects.filter(user_id=user_id, session_id=sid)
    user_type = request.session.get('user_type')
    return render(request, 'chatbot/index.html', {
        'history': history,
        'session_id': sid,
        'user_type': user_type,
    })


@login_required_session
@require_POST
@csrf_protect
def send(request):
    user_id = request.session['user_id']
    sid = request.session.get('chat_session_id') or secrets.token_hex(8)
    request.session['chat_session_id'] = sid
    message = (request.POST.get('message') or '').strip()
    if not message:
        return JsonResponse({'error': 'Empty message'}, status=400)
    history_qs = ChatMessage.objects.filter(user_id=user_id, session_id=sid).order_by('timestamp')[:20]
    gemini_history = []
    for m in history_qs:
        gemini_history.append({'role': 'user', 'parts': [m.message]})
        gemini_history.append({'role': 'model', 'parts': [m.response]})
    reply = _gemini_reply(message, gemini_history)
    ChatMessage.objects.create(user_id=user_id, message=message, response=reply, session_id=sid)
    return JsonResponse({'reply': reply})


@login_required_session
def history(request):
    user_id = request.session['user_id']
    sessions = (ChatMessage.objects.filter(user_id=user_id)
                .values('session_id').distinct().order_by('-session_id'))
    sid = request.GET.get('session') or request.session.get('chat_session_id')
    items = ChatMessage.objects.filter(user_id=user_id, session_id=sid) if sid else []
    return JsonResponse({
        'sessions': [s['session_id'] for s in sessions],
        'messages': [{'msg': i.message, 'reply': i.response, 'ts': i.timestamp.isoformat()} for i in items],
    })


@login_required_session
def new_chat(request):
    request.session['chat_session_id'] = secrets.token_hex(8)
    return redirect('chatbot_index')
