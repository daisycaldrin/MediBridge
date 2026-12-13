

from rest_framework import serializers
from .models import SupplyRequest


class SupplyRequestSerializer(serializers.ModelSerializer):

    requesting_facility_name = serializers.CharField(
        source='requesting_facility.name',
        read_only=True
    )

    supplying_facility_name = serializers.CharField(
        source='supplying_facility.name',
        read_only=True
    )

    inventory_item_name = serializers.CharField(
        source='inventory_item.name',
        read_only=True
    )

    class Meta:
        model = SupplyRequest
        fields = '__all__'

        read_only_fields = [
            'requesting_facility',
            'status',
            'request_date',
            'updated_at',
        ]

    def validate(self, data):
        requesting_facility = (
            self.context['request'].user.profile.facility
        )

        supplying_facility = data.get('supplying_facility')
        inventory_item = data.get('inventory_item')
        quantity = data.get('quantity_requested')

        if requesting_facility == supplying_facility:
            raise serializers.ValidationError(
                "You cannot request supplies from your own facility."
            )

        if inventory_item.facility != supplying_facility:
            raise serializers.ValidationError(
                "The selected inventory item does not belong to the supplying facility."
            )

        if quantity <= 0:
            raise serializers.ValidationError(
                "Requested quantity must be greater than zero."
            )

        if quantity > inventory_item.quantity:
            raise serializers.ValidationError(
                "The requested quantity exceeds the available stock."
            )

        return data
