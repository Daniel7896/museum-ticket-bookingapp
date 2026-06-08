import stripe
from django.conf import settings
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import MuseumTenant

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def create_checkout_session(request):
    """Creates a Stripe Checkout session for a Museum to subscribe."""
    museum = request.user.profile.museum
    
    if museum.subscription_status == 'active':
        return redirect('dashboard_home')
        
    try:
        # In a real app, you would have a Product/Price ID created in your Stripe Dashboard
        # For this prototype, we're assuming a fixed price or creating one dynamically
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'Museum SaaS Pro Subscription',
                    },
                    'unit_amount': 2999, # $29.99
                    'recurring': {'interval': 'month'},
                },
                'quantity': 1,
            }],
            mode='subscription',
            success_url=request.build_absolute_uri('/dashboard/') + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri('/dashboard/'),
            client_reference_id=museum.slug,
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        return HttpResponse(f"Error: {e}", status=500)

@csrf_exempt
def stripe_webhook(request):
    """Handles webhooks from Stripe to update subscription status."""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Invalid payload
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        return HttpResponse(status=400)

    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        museum_slug = session.get('client_reference_id')
        
        if museum_slug:
            try:
                museum = MuseumTenant.objects.get(slug=museum_slug)
                museum.stripe_customer_id = session.get('customer')
                museum.subscription_status = 'active'
                museum.save()
            except MuseumTenant.DoesNotExist:
                pass

    return HttpResponse(status=200)
