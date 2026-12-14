
from django.contrib import admin
from django.contrib import messages
from .models import InventoryItem
from .management.commands.seed_demo_inventory import Command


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

    actions = ['import_demo_inventory']

    @admin.action(description="Import MediBridge demo inventory")
    def import_demo_inventory(self, request, queryset):
        if not request.user.is_superuser:
            self.message_user(
                request,
                "Only a superuser can run this action.",
                level=messages.ERROR,
            )
            return

        try:
            Command().handle()
            self.message_user(
                request,
                "Demo inventory import completed. Check the inventory list.",
                level=messages.SUCCESS,
            )
        except Exception as error:
            self.message_user(
                request,
                f"Import failed: {error}",
                level=messages.ERROR,
            )
