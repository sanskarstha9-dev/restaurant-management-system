from rest_framework import serializers

from .models import DiningTable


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
