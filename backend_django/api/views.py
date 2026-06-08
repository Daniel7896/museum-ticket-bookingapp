from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
import requests

# ========================
# ✅ User Registration
# ========================
@api_view(['POST'])
def register_user(request):
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')

    if not username or not email or not password:
        return Response({'error': 'All fields are required'}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, email=email, password=password)
    return Response({'message': '✅ User created successfully'}, status=status.HTTP_201_CREATED)


# ========================
# ✅ User Login (JWT Auth)
# ========================
@api_view(['POST'])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({'error': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)

    user = authenticate(username=username, password=password)

    if user is not None:
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'username': user.username,
            'user_id': user.id,
        }, status=status.HTTP_200_OK)

    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# ========================
# ✅ Chatbot API (JWT Protected)
# ========================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chatbot_view(request):
    user = request.user
    user_id = user.id
    user_message = request.data.get("message")
    museum_slug = request.data.get("museum_slug", "louvre")  # Default to louvre if missing

    if not user_message:
        return Response({'error': 'No message provided'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # Forward to FastAPI Chatbot
        fastapi_url = "http://127.0.0.1:9000/chat"  # Changed to 9000 since uvicorn runs on 9000
        response = requests.post(
            fastapi_url,
            json={"message": user_message, "user_id": user_id, "museum_slug": museum_slug},
            timeout=10  # seconds
        )

        if response.status_code == 200:
            return Response(response.json(), status=status.HTTP_200_OK)
        else:
            return Response(
                {"error": "Chatbot service error", "details": response.text},
                status=response.status_code
            )

    except requests.exceptions.RequestException as e:
        return Response(
            {"error": "Failed to connect to chatbot service", "details": str(e)},
            status=status.HTTP_502_BAD_GATEWAY
        )

from core.models import MuseumTenant
from django.shortcuts import get_object_or_404

# ========================
# ✅ Museum Config API (Public)
# ========================
@api_view(['GET'])
def museum_config(request, slug):
    museum = get_object_or_404(MuseumTenant, slug=slug, is_active=True)
    return Response({
        'name': museum.name,
        'slug': museum.slug,
        'logo_url': museum.logo_url,
        'primary_color': museum.primary_color,
        'timings': museum.timings,
        'ticket_price_adult': museum.ticket_price_adult,
        'ticket_price_child': museum.ticket_price_child,
        'location': museum.location,
    }, status=status.HTTP_200_OK)
