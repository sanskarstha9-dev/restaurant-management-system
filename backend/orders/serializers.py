from rest_framework import serializers

from menu.models import MenuItem
from restaurant.serializers import StaffCodeSerializer

from .models import DiningTable, Order, OrderChangeLog, OrderItem


class DiningTableSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiningTable
        fields = ('id', 'name', 'capacity', 'is_active')

    def validate_is_active(self, is_active):
        if not is_active and self.instance and self.instance.is_occupied:
            raise serializers.ValidationError('This table has an open order, so it cannot be hidden now.')
        return is_active

    def to_representation(self, table):
        """Also tell the tables screen if the table is occupied, and by which order."""
        data = super().to_representation(table)
        order = table.current_order
        data['is_occupied'] = order is not None
        data['current_order'] = order.id if order else None
        return data


# ----- Reading orders -----

class OrderItemSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='menu_item.name')
    station = serializers.CharField(source='menu_item.station')
    line_total = serializers.DecimalField(max_digits=12, decimal_places=2)
    added_by = serializers.CharField(source='added_by.name')
    cancel_requested_by = serializers.CharField(source='cancel_requested_by.name', default=None)

    class Meta:
        model = OrderItem
        fields = (
            'id', 'menu_item', 'name', 'station', 'quantity', 'unit_price', 'line_total',
            'note', 'status', 'added_by', 'created_at', 'cancel_reason', 'cancel_requested_by',
        )


class OrderSerializer(serializers.ModelSerializer):
    table_name = serializers.CharField(source='table.name')
    opened_by = serializers.CharField(source='opened_by.name')
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2)
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = (
            'id', 'table', 'table_name', 'guest_count', 'status', 'opened_by',
            'created_at', 'closed_at', 'subtotal', 'items',
        )


class OrderChangeLogSerializer(serializers.ModelSerializer):
    action_name = serializers.CharField(source='get_action_display')
    done_by = serializers.CharField()

    class Meta:
        model = OrderChangeLog
        fields = ('id', 'action', 'action_name', 'details', 'done_by', 'created_at')


# ----- Changing orders (what the staff screen sends) -----

class NewItemSerializer(serializers.Serializer):
    """One line the staff member picked from the menu."""

    # Only items that customers can see on the menu right now can be ordered.
    menu_item = serializers.PrimaryKeyRelatedField(
        queryset=MenuItem.objects.filter(is_available=True, category__is_active=True),
        error_messages={'does_not_exist': 'This item is not available.'},
    )
    quantity = serializers.IntegerField(min_value=1, max_value=100)
    note = serializers.CharField(max_length=200, required=False, allow_blank=True)


class OpenOrderSerializer(StaffCodeSerializer):
    table = serializers.IntegerField()
    guest_count = serializers.IntegerField(min_value=1, max_value=500)
    items = NewItemSerializer(many=True, allow_empty=False)


class AddItemsSerializer(StaffCodeSerializer):
    items = NewItemSerializer(many=True, allow_empty=False)


class MoveTableSerializer(StaffCodeSerializer):
    table = serializers.IntegerField()


class RequestCancelSerializer(StaffCodeSerializer):
    reason = serializers.CharField(max_length=200)
