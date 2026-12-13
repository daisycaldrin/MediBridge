

from django.db import transaction
from django.utils import timezone

from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SupplyTransfer
from .serializers import SupplyTransferSerializer
from inventory.models import InventoryItem
from requests.models import SupplyRequest


def get_user_facility(user):
    profile = getattr(user, 'profile', None)

    if profile is None:
        raise PermissionDenied(
            'Your account is not linked to a facility.'
        )

    return profile.facility


class SupplyTransferListView(generics.ListAPIView):
    serializer_class = SupplyTransferSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        facility = get_user_facility(self.request.user)

        return SupplyTransfer.objects.select_related(
            'supply_request',
            'inventory_item',
            'sending_facility',
            'receiving_facility',
        ).filter(
            sending_facility=facility
        ) | SupplyTransfer.objects.select_related(
            'supply_request',
            'inventory_item',
            'sending_facility',
            'receiving_facility',
        ).filter(
            receiving_facility=facility
        )


class SupplyTransferCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        facility = get_user_facility(request.user)

        supply_request_id = request.data.get('supply_request')

        if not supply_request_id:
            return Response(
                {'error': 'A supply request ID is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            supply_request = SupplyRequest.objects.select_for_update().get(
                pk=supply_request_id,
                supplying_facility=facility
            )
        except SupplyRequest.DoesNotExist:
            return Response(
                {'error': 'Supply request not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if supply_request.status != 'approved':
            return Response(
                {'error': 'Only approved requests can be transferred.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if SupplyTransfer.objects.filter(
            supply_request=supply_request
        ).exists():
            return Response(
                {'error': 'A transfer already exists for this request.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        inventory_item = InventoryItem.objects.select_for_update().filter(
            pk=supply_request.inventory_item_id,
            facility=facility
        ).first()

        if inventory_item is None:
            return Response(
                {'error': 'The requested inventory item was not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if inventory_item.quantity < supply_request.quantity_requested:
            return Response(
                {'error': 'There is not enough stock to fulfil this request.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        transfer = SupplyTransfer.objects.create(
            supply_request=supply_request,
            inventory_item=inventory_item,
            sending_facility=supply_request.supplying_facility,
            receiving_facility=supply_request.requesting_facility,
            quantity_transferred=supply_request.quantity_requested,
            status='pending',
        )

        return Response(
            SupplyTransferSerializer(transfer).data,
            status=status.HTTP_201_CREATED
        )


class SupplyTransferStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, pk):
        facility = get_user_facility(request.user)

        try:
            transfer = SupplyTransfer.objects.select_for_update().select_related(
                'supply_request',
                'inventory_item',
                'sending_facility',
                'receiving_facility',
            ).get(pk=pk)
        except SupplyTransfer.DoesNotExist:
            return Response(
                {'error': 'Transfer not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        new_status = request.data.get('status')

        if new_status == 'in_transit':
            if transfer.sending_facility_id != facility.id:
                return Response(
                    {'error': 'Only the sending facility can dispatch this transfer.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            if transfer.status != 'pending':
                return Response(
                    {'error': 'Only pending transfers can be dispatched.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            item = InventoryItem.objects.select_for_update().filter(
                pk=transfer.inventory_item_id,
                facility=transfer.sending_facility
            ).first()

            if item is None:
                return Response(
                    {'error': 'The sending inventory item was not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            if item.quantity < transfer.quantity_transferred:
                return Response(
                    {'error': 'There is not enough stock to dispatch this transfer.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            item.quantity -= transfer.quantity_transferred
            item.save(update_fields=['quantity', 'last_updated'])

            transfer.status = 'in_transit'
            transfer.save(update_fields=['status'])

        elif new_status == 'delivered':
            if transfer.receiving_facility_id != facility.id:
                return Response(
                    {'error': 'Only the receiving facility can confirm delivery.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            if transfer.status != 'in_transit':
                return Response(
                    {'error': 'Only in-transit transfers can be delivered.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            source_item = transfer.inventory_item

            destination_item = InventoryItem.objects.select_for_update().filter(
                facility=transfer.receiving_facility,
                name__iexact=source_item.name,
                category=source_item.category,
                unit=source_item.unit,
                batch_number=source_item.batch_number,
            ).first()

            if destination_item:
                destination_item.quantity += transfer.quantity_transferred
                destination_item.save(
                    update_fields=['quantity', 'last_updated']
                )
            else:
                InventoryItem.objects.create(
                    facility=transfer.receiving_facility,
                    name=source_item.name,
                    category=source_item.category,
                    description=source_item.description,
                    quantity=transfer.quantity_transferred,
                    unit=source_item.unit,
                    minimum_stock_level=source_item.minimum_stock_level,
                    batch_number=source_item.batch_number,
                    expiry_date=source_item.expiry_date,
                )

            transfer.status = 'delivered'
            transfer.delivery_date = timezone.now()
            transfer.save(
                update_fields=['status', 'delivery_date']
            )

            supply_request = transfer.supply_request
            supply_request.status = 'completed'
            supply_request.save(update_fields=['status', 'updated_at'])

        else:
            return Response(
                {'error': 'Status must be in_transit or delivered.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            SupplyTransferSerializer(transfer).data,
            status=status.HTTP_200_OK
        )
