from rest_framework import serializers

from .models import RestaurantProfile


class PublicProfileSerializer(serializers.ModelSerializer):
    """What customers see on the home page. Billing settings are left out."""

    class Meta:
        model = RestaurantProfile
        fields = ('name', 'address', 'phone', 'email', 'opening_hours', 'about')


class RestaurantProfileSerializer(serializers.ModelSerializer):
    """All profile fields, including billing settings. The owner edits these."""

    class Meta:
        model = RestaurantProfile
        fields = (
            'name', 'address', 'phone', 'email', 'pan_number', 'opening_hours', 'about',
            'vat_rate', 'max_cashier_discount', 'updated_at',
        )
        read_only_fields = ('updated_at',)
