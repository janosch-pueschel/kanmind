from django.contrib.auth.models import User
from rest_framework import serializers

from user_auth.models import CustomUser


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate registration details and create a user account."""

    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ["fullname", "email", "password", "repeated_password"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, data):
        if data["repeated_password"] != data["password"]:
            raise serializers.ValidationError(
                "Repeated password does not match password"
            )
        return data

    def validate_email(self, value):
        if CustomUser.objects.filter(email=value):
            raise serializers.ValidationError("Email address already in use")

        return value

    def create(self, validated_data):
        validated_data.pop("repeated_password")
        validated_data["username"] = validated_data["email"]

        return CustomUser.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    """Validate the email and password submitted for login."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
