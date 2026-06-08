from django.shortcuts import render
from django.db import models
from django.contrib.auth.decorators import login_required
from booking.models import Booking

@login_required
def dashboard_home(request):
    # SECURITY: Ensure the user has a profile and a museum assigned.
    if not hasattr(request.user, 'profile') or not request.user.profile.museum:
        return render(request, 'dashboard/home.html', {
            'error_message': 'You are not assigned to a specific museum. Please contact support.',
            'total_bookings': 0,
            'total_revenue': 0,
        })
        
    museum = request.user.profile.museum

    # Check Subscription
    subscription_warning = None
    if museum.subscription_status != 'active':
        subscription_warning = f"Your account is currently on '{museum.subscription_status}' status. Upgrade to Pro to avoid interruptions."

    # ZERO-LEAKAGE: Strictly filter all queries by the logged-in user's museum
    tenant_bookings = Booking.objects.filter(museum=museum)
    
    total_bookings = tenant_bookings.count()
    total_revenue = tenant_bookings.aggregate(total=models.Sum('amount'))['total'] or 0

    context = {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'museum_name': museum.name,
        'subscription_warning': subscription_warning,
        'subscription_status': museum.subscription_status,
    }
    return render(request, 'dashboard/home.html', context)
