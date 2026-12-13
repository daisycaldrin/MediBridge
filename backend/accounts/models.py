

from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User

from facilities.models import Facility


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('facility_admin', 'Facility Admin'),
        ('staff', 'Staff'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    facility = models.ForeignKey(
        Facility,
        on_delete=models.PROTECT,
        related_name='users'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='staff'
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(role__in=['facility_admin', 'staff']),
                name='user_profile_valid_role'
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.facility.name}"
