from django.shortcuts import render
from booking.models import Booking

def dashboard_home(request):
    total_bookings = Booking.objects.count()
    total_revenue = sum(b.amount_paid for b in Booking.objects.all())  # update field name as per your model
    return render(request, 'dashboard/home.html', {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
    })
