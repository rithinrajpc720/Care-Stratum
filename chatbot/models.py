"""chatbot models — chat history for Gemini interactions."""
from django.db import models
from accounts.models import Login


class ChatMessage(models.Model):
    user = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='chat_messages')
    message = models.TextField()
    response = models.TextField()
    session_id = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_message'
        ordering = ['timestamp']

    def __str__(self):
        return f"Chat by {self.user} @ {self.timestamp:%Y-%m-%d %H:%M}"
