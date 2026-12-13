

from django.db import models
from django.db.models import Q


class Facility(models.Model):

    FACILITY_TYPES = [
        ('hospital', 'Hospital'),
        ('clinic', 'Clinic'),
        ('health_centre', 'Health Centre'),
        ('dispensary', 'Dispensary'),
    ]

    name = models.CharField(max_length=200)
    facility_type = models.CharField(
        max_length=50,
        choices=FACILITY_TYPES
    )
    registration_number = models.CharField(
        max_length=100,
        unique=True
    )
    county = models.CharField(max_length=100)
    town = models.CharField(max_length=100)
    address = models.TextField()
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~Q(name=''),
                name='facility_name_not_empty'
            ),
            models.CheckConstraint(
                condition=~Q(registration_number=''),
                name='facility_registration_not_empty'
            ),
            models.CheckConstraint(
                condition=~Q(county=''),
                name='facility_county_not_empty'
            ),
            models.CheckConstraint(
                condition=~Q(town=''),
                name='facility_town_not_empty'
            ),
        ]

    def __str__(self):
        return self.name
