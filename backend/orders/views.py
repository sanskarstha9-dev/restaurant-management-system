from rest_framework import viewsets

from accounts.permissions import IsOwnerOrCashierOrReadOnly
from menu.views import ProtectedDeleteMixin

from .models import DiningTable
from .serializers import DiningTableSerializer


class DiningTableViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    """
    /api/tables/       GET list, POST create
    /api/tables/<id>/  GET, PUT, PATCH, DELETE

    Any logged-in user can read. The owner and cashier can change.
    The staff login only sees active tables.
    """

    serializer_class = DiningTableSerializer
    permission_classes = [IsOwnerOrCashierOrReadOnly]
    protected_message = 'This table has old orders, so it cannot be deleted. Hide it instead.'

    def get_queryset(self):
        tables = DiningTable.objects.all()
        if self.request.user.is_staff_login:
            tables = tables.filter(is_active=True)
        return tables
