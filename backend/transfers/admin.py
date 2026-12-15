from django.contrib import admin
from .models import (
    SupplyTransfer,
    TransportPayment,
    MpesaCallbackEvent,
)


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

    list_filter = ('status', 'transfer_date')


@admin.register(TransportPayment)
class TransportPaymentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'transfer',
        'amount',
        'status',
        'result_code',
        'created_at',
    )
    readonly_fields = ('checkout_request_id', 'merchant_request_id')


@admin.register(MpesaCallbackEvent)
class MpesaCallbackEventAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'checkout_request_id',
        'processed',
        'processing_error',
        'created_at',
    )
    readonly_fields = ('payload',)