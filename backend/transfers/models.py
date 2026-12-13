
from django.db import models
from django.db.models import Q, F

from facilities.models import Facility
from inventory.models import InventoryItem
from requests.models import SupplyRequest


class SupplyTransfer(models.Model):

    TRANSFER_STATUS = [
        ('pending', 'Pending'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    supply_request = models.OneToOneField(
        SupplyRequest,
        on_delete=models.CASCADE,
        related_name='transfer'
    )

    inventory_item = models.ForeignKey(
        InventoryItem,
        on_delete=models.CASCADE,
        related_name='transfers'
    )

    sending_facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='outgoing_transfers'
    )

    receiving_facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='incoming_transfers'
    )

    quantity_transferred = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=TRANSFER_STATUS,
        default='pending'
    )

    transfer_date = models.DateTimeField(auto_now_add=True)
    delivery_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity_transferred__gt=0),
                name='transfer_quantity_greater_than_zero'
            ),
            models.CheckConstraint(
                condition=~Q(sending_facility_id=F('receiving_facility_id')),
                name='transfer_facilities_must_differ'
            ),
        ]

    def __str__(self):
        return (
            f"{self.inventory_item.name}: "
            f"{self.sending_facility.name} to "
            f"{self.receiving_facility.name}"
        )

