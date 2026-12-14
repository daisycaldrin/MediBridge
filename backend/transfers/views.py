
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    SupplyTransfer,
    TransportPayment,
    MpesaCallbackEvent,
)
from .serializers import SupplyTransferSerializer
from .mpesa import format_mpesa_phone, initiate_stk_push
from .callbacks import process_mpesa_callback_event

from inventory.models import InventoryItem
from requests.models import SupplyRequest


def get_user_facility(user):
    profile = getattr(user, 'profile', None)

    if profile is None:
        raise PermissionDenied(
            'Your account is not linked to a facility.'
        )

    return profile.facility


def validate_transport_cost(value):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError('Enter a valid transport cost.')

    if not amount.is_finite() or amount < 0:
        raise ValueError('Transport cost cannot be negative.')

    if amount != amount.to_integral_value():
        raise ValueError(
            'Transport cost must be a whole-number KES amount.'
        )

    return amount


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
        profile = getattr(request.user, 'profile', None)

        if profile is None:
            raise PermissionDenied(
                'Your account is not linked to a facility.'
            )

        facility = profile.facility
        transport_cost = Decimal('0.00')

        if 'transport_cost' in request.data:
            if profile.role != 'facility_admin':
                return Response(
                    {
                        'error': (
                            'Only a facility administrator can set '
                            'the transport cost.'
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

            try:
                transport_cost = validate_transport_cost(
                    request.data.get('transport_cost')
                )
            except ValueError as error:
                return Response(
                    {'error': str(error)},
                    status=status.HTTP_400_BAD_REQUEST
                )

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
            transport_cost=transport_cost,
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
                    {
                        'error': (
                            'Only the sending facility can dispatch '
                            'this transfer.'
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

            if transfer.status != 'pending':
                return Response(
                    {'error': 'Only pending transfers can be dispatched.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if transfer.transport_cost > 0:
                payment_confirmed = TransportPayment.objects.filter(
                    transfer=transfer,
                    amount=transfer.transport_cost,
                    status='paid'
                ).exists()

                if not payment_confirmed:
                    return Response(
                        {
                            'error': (
                                'Transport payment must be completed '
                                'before this transfer can be dispatched.'
                            )
                        },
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
                    {
                        'error': (
                            'There is not enough stock to dispatch '
                            'this transfer.'
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            item.quantity -= transfer.quantity_transferred
            item.save(update_fields=['quantity', 'last_updated'])

            transfer.status = 'in_transit'
            transfer.save(update_fields=['status'])

        elif new_status == 'delivered':
            if transfer.receiving_facility_id != facility.id:
                return Response(
                    {
                        'error': (
                            'Only the receiving facility can confirm '
                            'delivery.'
                        )
                    },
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


class TransportPaymentInitiateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        facility = get_user_facility(request.user)

        try:
            phone_number = format_mpesa_phone(
                request.data.get('phone_number')
            )
        except (ValueError, TypeError):
            return Response(
                {'error': 'Enter a valid Kenyan M-Pesa phone number.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            try:
                transfer = SupplyTransfer.objects.select_for_update().get(
                    pk=pk
                )
            except SupplyTransfer.DoesNotExist:
                return Response(
                    {'error': 'Transfer not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            if transfer.receiving_facility_id != facility.id:
                return Response(
                    {
                        'error': (
                            'Only the receiving facility can pay '
                            'the transport charge.'
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

            if transfer.status != 'pending':
                return Response(
                    {
                        'error': (
                            'Payment can only be initiated for '
                            'pending transfers.'
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            if transfer.transport_cost <= 0:
                return Response(
                    {'error': 'This transfer has no transport charge.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if TransportPayment.objects.filter(
                transfer=transfer,
                status='paid',
                amount=transfer.transport_cost
            ).exists():
                return Response(
                    {'error': 'Transport payment has already been completed.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if TransportPayment.objects.filter(
                transfer=transfer,
                status__in=['pending', 'initiated']
            ).exists():
                return Response(
                    {
                        'error': (
                            'A payment attempt is already pending. '
                            'Please wait for its result.'
                        )
                    },
                    status=status.HTTP_409_CONFLICT
                )

            payment = TransportPayment.objects.create(
                transfer=transfer,
                amount=transfer.transport_cost,
                phone_number=phone_number,
                status='pending',
            )

            payment_id = payment.id
            payment_amount = payment.amount

        try:
            mpesa_response = initiate_stk_push(
                phone_number=phone_number,
                amount=payment_amount,
                account_reference=f'MB-{pk}',
            )

        except Exception:
            TransportPayment.objects.filter(
                pk=payment_id,
                status='pending'
            ).update(
                result_description=(
                    'The STK Push submission could not be confirmed. '
                    'Check the transaction before attempting another payment.'
                ),
                updated_at=timezone.now(),
            )

            return Response(
                {
                    'error': (
                        'We could not confirm whether Safaricom '
                        'received the payment request. Do not retry '
                        'until the payment status has been checked.'
                    ),
                    'payment_id': payment_id,
                    'payment_status': 'pending',
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        response_code = mpesa_response.get('ResponseCode')
        checkout_id = mpesa_response.get('CheckoutRequestID')
        merchant_id = mpesa_response.get('MerchantRequestID')

        if str(response_code) != '0' or not checkout_id or not merchant_id:
            TransportPayment.objects.filter(
                pk=payment_id,
                status='pending'
            ).update(
                status='failed',
                result_code=str(mpesa_response.get('ResponseCode', '')),
                result_description=str(
                    mpesa_response.get('ResponseDescription')
                    or mpesa_response.get('errorMessage')
                    or 'Safaricom did not accept the STK Push request.'
                ),
                updated_at=timezone.now(),
            )

            return Response(
                {
                    'error': 'Safaricom did not accept the payment request.',
                    'payment_status': 'failed',
                    'details': (
                        mpesa_response.get('ResponseDescription')
                        or mpesa_response.get('errorMessage')
                        or 'Safaricom did not accept the STK Push request.'
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        updated = TransportPayment.objects.filter(
            pk=payment_id,
            status='pending'
        ).update(
            status='initiated',
            checkout_request_id=checkout_id,
            merchant_request_id=merchant_id,
            result_description=str(
                mpesa_response.get('ResponseDescription', '')
            ),
            updated_at=timezone.now(),
        )

        if not updated:
            return Response(
                {
                    'error': (
                        'The payment status changed while the request '
                        'was being processed. Check the payment record '
                        'before taking further action.'
                    ),
                    'payment_id': payment_id,
                },
                status=status.HTTP_409_CONFLICT
            )

        waiting_events = MpesaCallbackEvent.objects.filter(
            checkout_request_id=checkout_id,
            merchant_request_id=merchant_id,
            processed=False,
        )

        for event in waiting_events.iterator():
            process_mpesa_callback_event(event.pk)

        payment = TransportPayment.objects.get(pk=payment_id)

        if payment.status == 'paid':
            return Response(
                {
                    'message': 'Transport payment confirmed by Safaricom.',
                    'payment_id': payment_id,
                    'payment_status': 'paid',
                    'amount': str(payment.amount),
                    'receipt_number': payment.mpesa_receipt_number,
                },
                status=status.HTTP_200_OK
            )

        if payment.status == 'failed':
            return Response(
                {
                    'message': 'Safaricom reported that the payment failed.',
                    'payment_id': payment_id,
                    'payment_status': 'failed',
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                'message': (
                    'STK Push sent. Check your phone and enter '
                    'your M-Pesa PIN.'
                ),
                'payment_id': payment_id,
                'amount': str(payment_amount),
                'phone_number': phone_number,
                'payment_status': payment.status,
                'checkout_request_id': checkout_id,
            },
            status=status.HTTP_200_OK
        )
