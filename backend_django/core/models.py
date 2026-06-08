from django.db import models
from django.contrib.auth.models import User

class MuseumTenant(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    logo_url = models.URLField(blank=True, null=True)
    primary_color = models.CharField(max_length=7, default="#000000", help_text="Hex color code")
    
    # Information fields for the AI Chatbot
    timings = models.CharField(max_length=255, default="9 AM – 6 PM (Mon–Sat), Closed on Sunday")
    ticket_price_adult = models.DecimalField(max_digits=10, decimal_places=2, default=50.00)
    ticket_price_child = models.DecimalField(max_digits=10, decimal_places=2, default=20.00)
    location = models.TextField(default="Museum Road, City Center")
    
    # Stripe Billing
    stripe_customer_id = models.CharField(max_length=100, blank=True, null=True)
    subscription_status = models.CharField(max_length=50, default="trial", choices=[
        ('trial', 'Free Trial'),
        ('active', 'Active'),
        ('past_due', 'Past Due'),
        ('canceled', 'Canceled'),
    ])
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    museum = models.ForeignKey(MuseumTenant, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} Profile"

