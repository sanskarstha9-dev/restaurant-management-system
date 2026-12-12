from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import RestaurantProfile, StaffMember


class PublicProfileSerializer(serializers.ModelSerializer):
    """What customers see on the home page. Billing settings are left out."""

    class Meta:
        model = RestaurantProfile
        fields = ('name', 'address', 'phone', 'email', 'opening_hours', 'about')


class RestaurantProfileSerializer(serializers.ModelSerializer):
    """All profile fields, including billing settings. The owner edits these."""

    class Meta:
        model = RestaurantProfile
        fields = (
            'name', 'address', 'phone', 'email', 'pan_number', 'opening_hours', 'about',
            'vat_rate', 'max_cashier_discount', 'updated_at',
        )
        read_only_fields = ('updated_at',)


class StaffCodeSerializer(serializers.Serializer):
    """
    Checks the personal 4-digit code. Every order action includes the code,
    so it is checked on the server each time. After is_valid(), the staff
    member is in validated_data['staff'].
    """

    code = serializers.CharField(write_only=True)

    def validate(self, data):
        staff = StaffMember.find_by_code(data.pop('code'))
        if staff is None:
            raise serializers.ValidationError({'code': 'Wrong staff code.'})
        data['staff'] = staff
        return data


class StaffMemberSerializer(serializers.ModelSerializer):
    """
    Staff list for the owner and cashier. The code can be written but is
    never sent back, because only its hash is stored.
    """

    code = serializers.CharField(write_only=True, required=False)
    created_by = serializers.CharField(source='created_by.username', read_only=True, default=None)

    class Meta:
        model = StaffMember
        fields = ('id', 'name', 'code', 'is_active', 'created_by', 'created_at')
        read_only_fields = ('created_at',)

    def validate(self, data):
        is_new = self.instance is None
        is_reactivated = not is_new and not self.instance.is_active and data.get('is_active')

        if is_new and 'code' not in data:
            raise serializers.ValidationError({'code': 'A new staff member needs a 4-digit code.'})
        # While they were inactive, somebody else may have been given the same code.
        if is_reactivated and 'code' not in data:
            raise serializers.ValidationError({'code': 'Give a 4-digit code to activate this staff member again.'})
        return data

    def save_with_code(self, member, data):
        """Copy the values onto the staff member, hash the code (if given) and save."""
        code = data.pop('code', None)
        for field, value in data.items():
            setattr(member, field, value)
        if code is not None:
            try:
                member.set_code(code)
            except DjangoValidationError as error:
                raise serializers.ValidationError({'code': error.messages})
        member.save()
        return member

    def create(self, validated_data):
        return self.save_with_code(StaffMember(), validated_data)

    def update(self, instance, validated_data):
        return self.save_with_code(instance, validated_data)
