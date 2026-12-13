from django.contrib import admin
from .models import InventoryItem


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'facility',
        'category',
        'quantity',
        'unit',
        'minimum_stock_level',
        'expiry_date',
    )

    search_fields = (
        'name',
        'facility__name',
        'batch_number',
    )

    list_filter = (
        'category',
        'facility',
    )