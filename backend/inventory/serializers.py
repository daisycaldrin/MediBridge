

from rest_framework import serializers

from .models import InventoryItem


class InventoryItemSerializer(serializers.ModelSerializer):

    facility_name = serializers.CharField(
        source='facility.name',
        read_only=True
    )

    is_low_stock = serializers.ReadOnlyField()

    class Meta:
        model = InventoryItem

        fields = [
            'id',
            'facility',
            'facility_name',
            'name',
            'category',
            'description',
            'quantity',
            'unit',
            'minimum_stock_level',
            'batch_number',
            'expiry_date',
            'date_added',
            'last_updated',
            'is_low_stock',
        ]

        read_only_fields = [
            'id',
            'facility',
            'facility_name',
            'date_added',
            'last_updated',
            'is_low_stock',
        ]