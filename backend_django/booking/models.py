

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    museum = models.ForeignKey('core.MuseumTenant', on_delete=models.CASCADE, null=True, blank=True)
    museum_name = models.CharField(max_length=100)
    ticket_type = models.CharField(max_length=50)
    visit_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    def __str__(self):
        return f"{self.user.username} - {self.museum_name} on {self.visit_date}"
