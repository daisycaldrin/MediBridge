
from django.contrib import admin
from .models import SupplyRequest


@admin.register(SupplyRequest)
class SupplyRequestAdmin(admin.ModelAdmin):
    list_display = (
        'inventory_item',
        'requesting_facility',
        'supplying_facility',
        'quantity_requested',
        'status',
        'request_date',
    )

    search_fields = (
        'inventory_item__name',
        'requesting_facility__name',
        'supplying_facility__name',
    )

    list_filter = ('status', 'request_date')
