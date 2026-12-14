from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SupplyTransfer, TransportPayment, MpesaCallbackEvent
from .callbacks import process_mpesa_callback_event


class TransportPaymentStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        profile = getattr(request.user, 'profile', None)

        if profile is None:
            return Response(
                {'error': 'Your account is not linked to a facility.'},
                status=status.HTTP_403_FORBIDDEN
            )

        facility = profile.facility

        try:
            transfer = SupplyTransfer.objects.get(pk=pk)
        except SupplyTransfer.DoesNotExist:
            return Response(
                {'error': 'Transfer not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if facility.id not in (
            transfer.sending_facility_id,
            transfer.receiving_facility_id
        ):
            return Response(
                {'error': 'You cannot view this transfer payment.'},
                status=status.HTTP_403_FORBIDDEN
            )

        payment = (
            TransportPayment.objects
            .filter(transfer=transfer)
            .order_by('-created_at')
            .first()
        )

        if payment is None:
            return Response(
                {
                    'transfer_id': transfer.id,
                    'transport_cost': str(transfer.transport_cost),
                    'payment_status': 'not_started',
                    'message': 'No payment attempt has been made.'
                },
                status=status.HTTP_200_OK
            )

        if payment.checkout_request_id and payment.status != 'paid':
            waiting_events = MpesaCallbackEvent.objects.filter(
                checkout_request_id=payment.checkout_request_id,
                merchant_request_id=payment.merchant_request_id,
                processed=False,
            )

            for event in waiting_events.iterator():
                process_mpesa_callback_event(event.pk)

            payment.refresh_from_db()

        return Response(
            {
                'transfer_id': transfer.id,
                'payment_id': payment.id,
                'transport_cost': str(transfer.transport_cost),
                'amount': str(payment.amount),
                'phone_number': payment.phone_number,
                'payment_status': payment.status,
                'receipt_number': payment.mpesa_receipt_number or None,
                'result_description': payment.result_description,
                'created_at': payment.created_at,
                'updated_at': payment.updated_at,
            },
            status=status.HTTP_200_OK
        )