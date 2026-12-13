

from django.db import models
from django.db.models import Q

from facilities.models import Facility


class InventoryItem(models.Model):

    CATEGORIES = [
        ('medication', 'Medication'),
        ('equipment', 'Medical Equipment'),
        ('protective', 'Protective Equipment'),
        ('supplies', 'Medical Supplies'),
        ('other', 'Other'),
    ]

    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='inventory_items'
    )

    name = models.CharField(max_length=200)
    category = models.CharField(
        max_length=50,
        choices=CATEGORIES
    )
    description = models.TextField(blank=True)
    quantity = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=50)
    minimum_stock_level = models.PositiveIntegerField(default=10)
    batch_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gte=0),
                name='inventory_quantity_non_negative'
            ),
            models.CheckConstraint(
                condition=Q(minimum_stock_level__gte=0),
                name='inventory_minimum_stock_non_negative'
            ),
        ]

    def __str__(self):
        return f"{self.name} - {self.facility.name}"

    @property
    def is_low_stock(self):
        return self.quantity <= self.minimum_stock_level
