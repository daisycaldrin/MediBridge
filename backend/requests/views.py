

from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SupplyRequest
from .serializers import SupplyRequestSerializer


class SupplyRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = SupplyRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        facility = self.request.user.profile.facility

        return SupplyRequest.objects.filter(
            requesting_facility=facility
        ) | SupplyRequest.objects.filter(
            supplying_facility=facility
        )

    def perform_create(self, serializer):
        serializer.save(
            requesting_facility=self.request.user.profile.facility
        )


class SupplyRequestDecisionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):
        facility = request.user.profile.facility

        try:
            supply_request = SupplyRequest.objects.select_for_update().get(
                pk=pk,
                supplying_facility=facility
            )
        except SupplyRequest.DoesNotExist:
            return Response(
                {'error': 'Supply request not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        decision = request.data.get('decision')

        if supply_request.status != 'pending':
            return Response(
                {'error': 'This request has already been processed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if decision not in ['approved', 'rejected']:
            return Response(
                {'error': 'Decision must be approved or rejected.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        supply_request.status = decision
        supply_request.save(update_fields=['status', 'updated_at'])

        return Response(
            SupplyRequestSerializer(supply_request).data,
            status=status.HTTP_200_OK
        )
