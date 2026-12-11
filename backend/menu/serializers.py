from rest_framework import serializers

from .models import Category, MenuItem


class PublicMenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = ('id', 'name', 'description', 'price')


class PublicCategorySerializer(serializers.ModelSerializer):
    # "available_items" is filled in by the view (only items customers can order).
    items = PublicMenuItemSerializer(source='available_items', many=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'items')
