

from django.db import models
from django.contrib.auth.models import User

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework import status

from facilities.models import Facility
from inventory.models import InventoryItem
from requests.models import SupplyRequest
from transfers.models import SupplyTransfer
from accounts.models import UserProfile


class AdminDashboardView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response({
            "facilities": Facility.objects.count(),
            "users": User.objects.count(),
            "inventory_items": InventoryItem.objects.count(),
            "pending_requests": SupplyRequest.objects.filter(
                status="pending"
            ).count(),
            "pending_transfers": SupplyTransfer.objects.filter(
                status="pending"
            ).count(),
            "low_stock_items": InventoryItem.objects.filter(
                quantity__lte=models.F("minimum_stock_level")
            ).count(),
        })


class AdminFacilitiesView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        facilities = Facility.objects.all().order_by('name')

        data = list(facilities.values(
            'id',
            'name',
            'facility_type',
            'registration_number',
            'county',
            'town',
            'phone_number',
            'email',
            'created_at',
        ))

        return Response(data)


class AdminUsersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        users = User.objects.all().order_by('username')
        data = []

        for user in users:
            profile = getattr(user, 'profile', None)

            data.append({
                "id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "is_staff": user.is_staff,
                "is_active": user.is_active,
                "facility": profile.facility.name if profile else None,
                "role": (
                    "system_admin" if user.is_superuser
                    else profile.role if profile
                    else "admin" if user.is_staff
                    else None
                ),
                "created_at": user.date_joined,
            })

        return Response(data)


class AdminUserRoleUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, user_id):
        if not request.user.is_superuser:
            return Response(
                {"error": "Only the system administrator can change user roles."},
                status=status.HTTP_403_FORBIDDEN
            )

        new_role = request.data.get('role')

        if new_role not in ['staff', 'facility_admin']:
            return Response(
                {"error": "Invalid role. Choose staff or facility_admin."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if user.is_superuser:
            return Response(
                {"error": "System administrator roles cannot be changed here."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            profile = UserProfile.objects.get(user=user)
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "This account has no facility profile."},
                status=status.HTTP_400_BAD_REQUEST
            )

        profile.role = new_role
        profile.save(update_fields=['role'])

        return Response({
            "message": "User role updated successfully.",
            "user_id": user.id,
            "username": user.username,
            "role": profile.role,
            "facility": profile.facility.name,
        })


class AdminInventoryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        items = InventoryItem.objects.select_related(
            'facility'
        ).all().order_by('name')

        data = []

        for item in items:
            data.append({
                "id": item.id,
                "name": item.name,
                "category": item.category,
                "facility": item.facility.name,
                "quantity": item.quantity,
                "unit": item.unit,
                "minimum_stock_level": item.minimum_stock_level,
                "is_low_stock": item.is_low_stock,
                "expiry_date": item.expiry_date,
                "last_updated": item.last_updated,
            })

        return Response(data)


class AdminRequestsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        requests = SupplyRequest.objects.select_related(
            'requesting_facility',
            'supplying_facility',
            'inventory_item'
        ).all().order_by('-request_date')

        data = []

        for item in requests:
            data.append({
                "id": item.id,
                "requesting_facility": item.requesting_facility.name,
                "supplying_facility": item.supplying_facility.name,
                "inventory_item": item.inventory_item.name,
                "quantity_requested": item.quantity_requested,
                "reason": item.reason,
                "status": item.status,
                "request_date": item.request_date,
                "updated_at": item.updated_at,
            })

        return Response(data)


class AdminTransfersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        transfers = SupplyTransfer.objects.select_related(
            'inventory_item',
            'sending_facility',
            'receiving_facility',
        ).all().order_by('-transfer_date')

        data = []

        for transfer in transfers:
            data.append({
                "id": transfer.id,
                "inventory_item": transfer.inventory_item.name,
                "sending_facility": transfer.sending_facility.name,
                "receiving_facility": transfer.receiving_facility.name,
                "quantity_transferred": transfer.quantity_transferred,
                "status": transfer.status,
                "transfer_date": transfer.transfer_date,
                "delivery_date": transfer.delivery_date,
                "notes": transfer.notes,
            })

        return Response(data)
