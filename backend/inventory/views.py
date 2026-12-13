


from django.db import models

from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied

from .models import InventoryItem
from .serializers import InventoryItemSerializer


def get_user_facility(user):
    profile = getattr(user, 'profile', None)

    if profile is None:
        raise PermissionDenied(
            'Your account is not linked to a facility.'
        )

    return profile.facility


class InventoryListCreateView(generics.ListCreateAPIView):
    serializer_class = InventoryItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        facility = get_user_facility(self.request.user)

        queryset = InventoryItem.objects.select_related(
            'facility'
        ).filter(facility=facility)

        low_stock = self.request.query_params.get('low_stock')

        if low_stock == 'true':
            queryset = queryset.filter(
                quantity__lte=models.F('minimum_stock_level')
            )

        surplus = self.request.query_params.get('surplus')

        if surplus == 'true':
            queryset = queryset.filter(
                quantity__gte=models.F('minimum_stock_level') * 2
            )

        return queryset

    def perform_create(self, serializer):
        facility = get_user_facility(self.request.user)

        serializer.save(facility=facility)


class AvailableInventoryListView(generics.ListAPIView):
    serializer_class = InventoryItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        current_facility = get_user_facility(self.request.user)

        return InventoryItem.objects.select_related(
            'facility'
        ).filter(
            quantity__gte=models.F('minimum_stock_level') * 2
        ).exclude(
            facility=current_facility
        )
