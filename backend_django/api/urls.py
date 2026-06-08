from django.urls import path
from .views import register_user, login_user, chatbot_view, museum_config

urlpatterns = [
    path('chatbot/', chatbot_view, name='chatbot'),  # 🔥 Added Chatbot Route
    path('museums/<slug:slug>/', museum_config, name='museum_config'),
]
