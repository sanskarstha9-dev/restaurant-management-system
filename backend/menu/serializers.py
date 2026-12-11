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


# ----- Used by the owner's menu screens (and to read the menu when logged in) -----

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'sort_order', 'is_active')


class MenuItemSerializer(serializers.ModelSerializer):
    # Read-only extra field so the frontend can show the category name easily.
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = MenuItem
        fields = (
            'id', 'category', 'category_name', 'name', 'description',
            'price', 'station', 'is_available',
        )
