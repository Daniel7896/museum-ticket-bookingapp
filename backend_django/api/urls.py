from django.urls import path
from .views import register_user, login_user, chatbot_view

urlpatterns = [
    path('chatbot/', chatbot_view, name='chatbot'),  # 🔥 Added Chatbot Route
]
