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

    transport_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )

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
            models.CheckConstraint(
                condition=Q(transport_cost__gte=0),
                name='transfer_transport_cost_nonnegative'
            ),
        ]

    def __str__(self):
        return (
            f"{self.inventory_item.name}: "
            f"{self.sending_facility.name} to "
            f"{self.receiving_facility.name}"
        )


class TransportPayment(models.Model):

    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('initiated', 'Initiated'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]

    transfer = models.ForeignKey(
        SupplyTransfer,
        on_delete=models.PROTECT,
        related_name='transport_payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    phone_number = models.CharField(max_length=15)

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    checkout_request_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    merchant_request_id = models.CharField(
        max_length=100,
        blank=True
    )

    mpesa_receipt_number = models.CharField(
        max_length=30,
        unique=True,
        null=True,
        blank=True
    )

    result_code = models.CharField(
        max_length=20,
        blank=True
    )

    result_description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name='transport_payment_amount_greater_than_zero'
            ),
            models.UniqueConstraint(
                fields=['transfer'],
                condition=Q(status__in=['pending', 'initiated']),
                name='one_active_payment_per_transfer',
            ),
        ]

    def __str__(self):
        return f"Transport payment for transfer {self.transfer_id}"


class MpesaCallbackEvent(models.Model):

    checkout_request_id = models.CharField(
        max_length=100,
        db_index=True
    )

    merchant_request_id = models.CharField(
        max_length=100,
        blank=True
    )

    payload = models.JSONField()

    processed = models.BooleanField(default=False)

    processing_error = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    processed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"M-Pesa callback event {self.pk}"
