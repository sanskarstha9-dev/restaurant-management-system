from rest_framework import serializers

from orders.models import OrderItem
from orders.serializers import OrderItemSerializer

from .models import Bill, Payment


class PaymentSerializer(serializers.ModelSerializer):
    method_name = serializers.CharField(source='get_method_display')
    received_by = serializers.CharField(source='received_by.username')

    class Meta:
        model = Payment
        fields = ('id', 'method', 'method_name', 'amount', 'received_by', 'created_at')


class BillSerializer(serializers.ModelSerializer):
    """Everything needed to show or print the bill."""

    table_name = serializers.CharField(source='order.table.name')
    guest_count = serializers.IntegerField(source='order.guest_count')
    items = serializers.SerializerMethodField()
    discount_by = serializers.CharField(source='discount_by.username', default=None)
    created_by = serializers.CharField(source='created_by.username')
    payments = PaymentSerializer(many=True)

    class Meta:
        model = Bill
        fields = (
            'id', 'order', 'table_name', 'guest_count', 'items',
            'subtotal', 'discount_amount', 'discount_reason', 'discount_by',
            'taxable_amount', 'vat_rate', 'vat_amount', 'grand_total',
            'is_paid', 'paid_at', 'payments', 'created_by', 'created_at',
        )

    def get_items(self, bill):
        # Cancelled items are not charged, so they are not on the bill.
        items = [item for item in bill.order.items.all() if item.status != OrderItem.Status.CANCELLED]
        return OrderItemSerializer(items, many=True).data


# ----- What the cashier screen sends -----

class MakeBillSerializer(serializers.Serializer):
    order = serializers.IntegerField()


class DiscountSerializer(serializers.Serializer):
    percent = serializers.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=100)
    reason = serializers.CharField(max_length=200, required=False, allow_blank=True, default='')

    def validate(self, data):
        if data['percent'] == 0:
            data['reason'] = ''  # removing a discount needs no reason
        elif not data['reason']:
            raise serializers.ValidationError({'reason': 'Write a reason for the discount.'})
        return data


class PaySerializer(serializers.Serializer):
    method = serializers.ChoiceField(choices=Payment.Method.choices)
