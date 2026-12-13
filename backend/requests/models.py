

from django.db import models
from django.db.models import Q, F

from facilities.models import Facility
from inventory.models import InventoryItem


class SupplyRequest(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]

    requesting_facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='sent_requests'
    )

    supplying_facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='received_requests'
    )

    inventory_item = models.ForeignKey(
        InventoryItem,
        on_delete=models.CASCADE,
        related_name='supply_requests'
    )

    quantity_requested = models.PositiveIntegerField()
    reason = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    request_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity_requested__gt=0),
                name='request_quantity_greater_than_zero'
            ),
            models.CheckConstraint(
                condition=~Q(
                    requesting_facility_id=F('supplying_facility_id')
                ),
                name='request_facilities_must_differ'
            ),
        ]

    def __str__(self):
        return (
            f"{self.inventory_item.name} - "
            f"{self.requesting_facility.name}"
        )
