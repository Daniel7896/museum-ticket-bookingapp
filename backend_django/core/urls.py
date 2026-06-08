from django.urls import path
from .views import signup_view, login_view, logout_view
from .billing_views import create_checkout_session, stripe_webhook

urlpatterns = [
    path('signup/', signup_view, name='signup'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('billing/checkout/', create_checkout_session, name='stripe_checkout'),
    path('billing/webhook/', stripe_webhook, name='stripe_webhook'),
]
