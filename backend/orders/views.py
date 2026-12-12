from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsOwner, IsOwnerOrCashier, IsOwnerOrCashierOrReadOnly, IsStaffLogin
from menu.views import ProtectedDeleteMixin

from . import services
from .models import DiningTable, Order
from .serializers import (
    AddItemsSerializer, DiningTableSerializer, MoveTableSerializer, OpenOrderSerializer,
    OrderChangeLogSerializer, OrderSerializer, RequestCancelSerializer,
)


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


def validated(serializer_class, request):
    """Check the request body and return the clean values (or send a 400 error)."""
    serializer = serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


class OrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    /api/orders/       GET list (optional ?status=OPEN and ?table=<id>), POST open a new order
    /api/orders/<id>/  GET one order with its items
    /api/orders/<id>/add-items/   POST {"code", "items": [...]}
    /api/orders/<id>/move-table/  POST {"code", "table"}
    /api/orders/<id>/changes/     GET the change log (owner only)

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
        if self.action == 'changes':
            return [IsOwner()]
        return [IsStaffLogin()]

    def get_queryset(self):
        orders = Order.objects.select_related('table', 'opened_by').prefetch_related(
            'items__menu_item', 'items__added_by', 'items__cancel_requested_by',
        )
        if self.request.user.is_staff_login:
            orders = orders.filter(status=Order.Status.OPEN)
        order_status = self.request.query_params.get('status')
        if order_status:
            orders = orders.filter(status=order_status)
        table_id = self.request.query_params.get('table', '')
        if table_id.isdecimal():
            orders = orders.filter(table_id=table_id)
        return orders

    def create(self, request):
        data = validated(OpenOrderSerializer, request)
        order = services.open_order(data['table'], data['guest_count'], data['items'], data['staff'])
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], url_path='add-items')
    def add_items(self, request, pk=None):
        data = validated(AddItemsSerializer, request)
        order = services.add_items(self.get_object().pk, data['items'], data['staff'])
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], url_path='move-table')
    def move_table(self, request, pk=None):
        data = validated(MoveTableSerializer, request)
        order = services.move_table(self.get_object().pk, data['table'], data['staff'])
        return Response(OrderSerializer(order).data)

    @action(detail=True)
    def changes(self, request, pk=None):
        logs = self.get_object().change_logs.select_related('staff_member', 'user')
        return Response(OrderChangeLogSerializer(logs, many=True).data)


class OrderItemViewSet(viewsets.ViewSet):
    """
    Cancelling one item of an order. Each action returns the whole order.

    /api/order-items/<id>/request-cancel/  POST {"code", "reason"} (staff)
    /api/order-items/<id>/approve-cancel/  POST (cashier or owner)
    /api/order-items/<id>/reject-cancel/   POST (cashier or owner)
    """

    lookup_value_regex = r'\d+'  # the id must be a number

    @action(detail=True, methods=['post'], url_path='request-cancel', permission_classes=[IsStaffLogin])
    def request_cancel(self, request, pk=None):
        data = validated(RequestCancelSerializer, request)
        order = services.request_cancel(pk, data['reason'], data['staff'])
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], url_path='approve-cancel', permission_classes=[IsOwnerOrCashier])
    def approve_cancel(self, request, pk=None):
        order = services.approve_cancel(pk, request.user)
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], url_path='reject-cancel', permission_classes=[IsOwnerOrCashier])
    def reject_cancel(self, request, pk=None):
        order = services.reject_cancel(pk, request.user)
        return Response(OrderSerializer(order).data)
