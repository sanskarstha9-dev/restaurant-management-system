from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsOwnerOrCashierOrReadOnly, IsStaffLogin
from menu.views import ProtectedDeleteMixin

from . import services
from .models import DiningTable, Order
from .serializers import DiningTableSerializer, OpenOrderSerializer, OrderSerializer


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


class OrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    /api/orders/       GET list (optional ?status=OPEN), POST open a new order
    /api/orders/<id>/  GET one order with its items

    The staff login only sees open orders. The owner and cashier see all.
    Opening an order needs the staff login and a staff code:
        {"code": "1234", "table": 1, "guest_count": 2,
         "items": [{"menu_item": 5, "quantity": 2, "note": "less spicy"}]}
    """

    serializer_class = OrderSerializer

    def get_permissions(self):
        # Reading is for any login. Changing an order is for the staff screen.
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsStaffLogin()]

    def get_queryset(self):
        orders = Order.objects.select_related('table', 'opened_by').prefetch_related(
            'items__menu_item', 'items__added_by',
        )
        if self.request.user.is_staff_login:
            orders = orders.filter(status=Order.Status.OPEN)
        order_status = self.request.query_params.get('status')
        if order_status:
            orders = orders.filter(status=order_status)
        return orders

    def create(self, request):
        serializer = OpenOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        order = services.open_order(data['table'], data['guest_count'], data['items'], data['staff'])
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
