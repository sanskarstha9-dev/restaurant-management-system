from django.db.models import Prefetch
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, MenuItem
from .serializers import PublicCategorySerializer


class PublicMenuView(APIView):
    """
    GET /api/public/menu/ - the read-only menu opened by the QR code (no login).
    Shows only active categories and available items.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        # Load each category together with its available items in one go,
        # instead of one database query per category.
        categories = Category.objects.filter(is_active=True).prefetch_related(
            Prefetch(
                'items',
                queryset=MenuItem.objects.filter(is_available=True).order_by('name'),
                to_attr='available_items',
            )
        )
        # Skip categories that have nothing to order right now.
        categories = [category for category in categories if category.available_items]
        return Response(PublicCategorySerializer(categories, many=True).data)
