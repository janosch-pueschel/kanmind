from django.contrib.auth import authenticate, login
from rest_framework import permissions, serializers
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from user_auth.api.serializers import LoginSerializer, RegistrationSerializer


class RegistrationView(APIView):
    """Register a user and return an authentication token and user data."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        data = request.data
        serializer = RegistrationSerializer(data=data)

        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token, _ = Token.objects.get_or_create(user=user)

        return Response(
            {
                "token": token.key,
                "fullname": user.fullname,
                "email": user.email,
                "user_id": user.id,
            },
            status=201,
        )


class LoginView(APIView):
    """Authenticate a user and return an authentication token and user data."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        data = request.data
        serializer = LoginSerializer(data=data)

        serializer.is_valid(raise_exception=True)

        user = authenticate(
            request,
            username=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )

        if user is not None:
            token, _ = Token.objects.get_or_create(user=user)
            return Response(
                {
                    "token": token.key,
                    "fullname": user.fullname,
                    "email": user.email,
                    "user_id": user.id,
                },
                status=200,
            )

        return Response({"error": "Invalid user credentials"}, status=400)
