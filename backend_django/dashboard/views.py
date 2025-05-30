from django.shortcuts import render
from django.db import models
from booking.models import Booking  # Assuming you have a Booking model with a price/amount field

def dashboard_home(request):
    total_bookings = Booking.objects.count()
    total_revenue = Booking.objects.aggregate(total=models.Sum('amount'))['total'] or 0

    context = {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
    }
    return render(request, 'dashboard/home.html', context)
