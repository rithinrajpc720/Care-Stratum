from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='chatbot_index'),
    path('send/', views.send, name='chatbot_send'),
    path('history/', views.history, name='chatbot_history'),
    path('new/', views.new_chat, name='chatbot_new'),
]
