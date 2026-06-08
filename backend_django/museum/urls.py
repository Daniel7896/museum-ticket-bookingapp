# museum/urls.py

from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from booking.views import RegisterView, BookingListCreateView
from django.http import HttpResponse

# Root view for testing
def home(request):
    return HttpResponse("✅ Django Backend is Running!")

urlpatterns = [
    path('', home),  # 👈 Root route that returns a simple message
    path('admin/', admin.site.urls),
    path('api/register/', RegisterView.as_view(), name='register'),
    path('api/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/bookings/', BookingListCreateView.as_view(), name='booking_list_create'),
    path('api/', include('api.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('', include('core.urls')), # Includes signup, login, logout
]
