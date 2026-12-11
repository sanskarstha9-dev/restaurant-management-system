from django.db.models import Prefetch, ProtectedError
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsOwnerOrReadOnly

from .models import Category, MenuItem
from .serializers import CategorySerializer, MenuItemSerializer, PublicCategorySerializer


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


class ProtectedDeleteMixin:
    """
    Turns "cannot delete, it is still used" database errors into a clear
    400 message, instead of a server error.
    """

    protected_message = 'This cannot be deleted because it is still in use.'

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({'detail': self.protected_message}, status=status.HTTP_400_BAD_REQUEST)


class CategoryViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    """
    /api/menu/categories/       GET list, POST create
    /api/menu/categories/<id>/  GET, PUT, PATCH, DELETE

    Any logged-in user can read. Only the owner can change.
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsOwnerOrReadOnly]
    protected_message = 'This category still has menu items. Move or delete them first, or hide the category.'


class MenuItemViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    """
    /api/menu/items/            GET list (optional ?category=<id>), POST create
    /api/menu/items/<id>/       GET, PUT, PATCH, DELETE

    Any logged-in user can read. Only the owner can change.
    """

    serializer_class = MenuItemSerializer
    permission_classes = [IsOwnerOrReadOnly]
    protected_message = 'This item is on old orders, so it cannot be deleted. Mark it as not available instead.'

    def get_queryset(self):
        items = MenuItem.objects.select_related('category')
        category_id = self.request.query_params.get('category')
        if category_id:
            items = items.filter(category_id=category_id)
        return items
