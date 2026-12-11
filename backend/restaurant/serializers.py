from rest_framework import serializers

from .models import RestaurantProfile


class PublicProfileSerializer(serializers.ModelSerializer):
    """What customers see on the home page. Billing settings are left out."""

    class Meta:
        model = RestaurantProfile
        fields = ('name', 'address', 'phone', 'email', 'opening_hours', 'about')
