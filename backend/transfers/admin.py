from django.contrib import admin
from .models import SupplyTransfer


@admin.register(SupplyTransfer)
class SupplyTransferAdmin(admin.ModelAdmin):
    list_display = (
        'inventory_item',
        'sending_facility',
        'receiving_facility',
        'quantity_transferred',
        'status',
        'transfer_date',
    )

    search_fields = (
        'inventory_item__name',
        'sending_facility__name',
        'receiving_facility__name',
    )

    list_filter = (
        'status',
        'transfer_date',
    )