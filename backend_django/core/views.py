from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils.text import slugify
from .models import MuseumTenant, UserProfile

def signup_view(request):
    if request.method == 'POST':
        museum_name = request.POST.get('museum_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if not museum_name or not email or not password:
            messages.error(request, "All fields are required.")
            return redirect('signup')
            
        # Create a unique slug for the museum
        base_slug = slugify(museum_name)
        slug = base_slug
        counter = 1
        while MuseumTenant.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
            
        # Create the Museum Tenant
        museum = MuseumTenant.objects.create(
            name=museum_name,
            slug=slug,
            # We'll default to a 14-day free trial later with Stripe
        )
        
        # Create the User (using email as username for simplicity)
        if User.objects.filter(username=email).exists():
            messages.error(request, "Email is already registered.")
            return redirect('signup')
            
        user = User.objects.create_user(username=email, email=email, password=password)
        
        # Link User to Museum via UserProfile
        UserProfile.objects.create(user=user, museum=museum)
        
        # Auto-login the user after signup
        login(request, user)
        messages.success(request, f"Welcome! {museum_name} has been successfully registered.")
        return redirect('dashboard_home')
        
    return render(request, 'core/signup.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard_home')
        else:
            messages.error(request, "Invalid email or password.")
            return redirect('login')
            
    return render(request, 'core/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')
