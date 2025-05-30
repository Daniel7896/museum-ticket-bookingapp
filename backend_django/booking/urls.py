from django.urls import path
from . import views

urlpatterns = [
    # Auth/Register
    path('register/', views.RegisterView.as_view(), name='register'),

    # Booking APIs
    path('bookings/', views.BookingList.as_view(), name='booking_list'),
    path('bookings/new/', views.BookingCreate.as_view(), name='create_booking'),
    path('bookings/<int:pk>/', views.BookingDetail.as_view(), name='booking_detail'),
    path('chat/', views.chat_api, name='chat_api'),
]
