from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    """The logged-in user's details, sent to the frontend after login."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'role')


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
