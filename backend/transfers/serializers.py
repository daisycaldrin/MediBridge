

from rest_framework import serializers

from .models import SupplyTransfer


class SupplyTransferSerializer(serializers.ModelSerializer):

    inventory_item_name = serializers.CharField(
        source='inventory_item.name',
        read_only=True
    )

    sending_facility_name = serializers.CharField(
        source='sending_facility.name',
        read_only=True
    )

    receiving_facility_name = serializers.CharField(
        source='receiving_facility.name',
        read_only=True
    )

    class Meta:
        model = SupplyTransfer
        fields = '__all__'

        read_only_fields = [
            'id',
            'supply_request',
            'inventory_item',
            'sending_facility',
            'receiving_facility',
            'quantity_transferred',
            'status',
            'transfer_date',
            'delivery_date',
            'notes',
            'inventory_item_name',
            'sending_facility_name',
            'receiving_facility_name',
        ]
