from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsOwnerOrCashier
from orders.views import validated

from . import services
from .models import Bill
from .serializers import BillSerializer, DiscountSerializer, MakeBillSerializer, PaySerializer


class BillViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    /api/bills/                GET list (optional ?is_paid=true or false)
                               POST {"order": 5} - make the bill, or update the unpaid one
    /api/bills/<id>/           GET one bill with its items (for printing)
    /api/bills/<id>/discount/  POST {"percent": 5, "reason": "Regular guest"}
    /api/bills/<id>/pay/       POST {"method": "CASH"}

    Owner and cashier only.
    """

    serializer_class = BillSerializer
    permission_classes = [IsOwnerOrCashier]

    def get_queryset(self):
        bills = Bill.objects.select_related('order__table', 'discount_by', 'created_by').prefetch_related(
            'payments__received_by', 'order__items__menu_item',
            'order__items__added_by', 'order__items__cancel_requested_by',
        )
        is_paid = self.request.query_params.get('is_paid')
        if is_paid in ('true', 'false'):
            bills = bills.filter(is_paid=(is_paid == 'true'))
        return bills

    def create(self, request):
        data = validated(MakeBillSerializer, request)
        bill = services.make_bill(data['order'], request.user)
        return Response(BillSerializer(bill).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def discount(self, request, pk=None):
        data = validated(DiscountSerializer, request)
        bill = services.give_discount(self.get_object().pk, data['percent'], data['reason'], request.user)
        return Response(BillSerializer(bill).data)

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        data = validated(PaySerializer, request)
        bill = services.pay_bill(self.get_object().pk, data['method'], request.user)
        return Response(BillSerializer(bill).data)
