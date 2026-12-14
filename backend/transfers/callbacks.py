
import logging
from decimal import Decimal, InvalidOperation

from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import MpesaCallbackEvent, TransportPayment
from .mpesa import format_mpesa_phone, query_stk_push


logger = logging.getLogger(__name__)


def process_mpesa_callback_event(event_id):
    """Process a stored callback after matching it to a payment."""

    try:
        with transaction.atomic():
            event = (
                MpesaCallbackEvent.objects
                .select_for_update()
                .get(pk=event_id)
            )

            if event.processed:
                return True

            callback = event.payload
            checkout_id = event.checkout_request_id
            merchant_id = event.merchant_request_id
            callback_result = callback.get('ResultCode')

            payment = (
                TransportPayment.objects
                .select_for_update()
                .filter(checkout_request_id=checkout_id)
                .first()
            )

            if payment is None:
                event.processing_error = (
                    'Waiting for the payment checkout ID to be saved.'
                )
                event.save(update_fields=['processing_error'])
                return False

            if payment.status == 'paid':
                event.processed = True
                event.processed_at = timezone.now()
                event.processing_error = ''
                event.save(update_fields=[
                    'processed', 'processed_at', 'processing_error'
                ])
                return True

            if (
                not merchant_id
                or merchant_id != payment.merchant_request_id
            ):
                event.processing_error = 'Merchant request ID mismatch.'
                event.save(update_fields=['processing_error'])
                return False

            if str(callback_result) != '0':
                payment.status = 'failed'
                payment.result_code = str(callback_result)
                payment.result_description = str(
                    callback.get('ResultDesc', 'Payment failed.')
                )
                payment.save(update_fields=[
                    'status', 'result_code',
                    'result_description', 'updated_at'
                ])

                event.processed = True
                event.processed_at = timezone.now()
                event.processing_error = ''
                event.save(update_fields=[
                    'processed', 'processed_at', 'processing_error'
                ])
                return True

            metadata_items = (
                callback.get('CallbackMetadata', {}).get('Item', [])
            )
            metadata = {
                item.get('Name'): item.get('Value')
                for item in metadata_items
                if item.get('Name')
            }

            try:
                callback_amount = Decimal(str(metadata['Amount']))
                callback_phone = format_mpesa_phone(
                    metadata['PhoneNumber']
                )
                receipt_number = str(
                    metadata['MpesaReceiptNumber']
                ).strip()

                if not receipt_number:
                    raise ValueError('Missing receipt number.')

            except (
                KeyError, ValueError, TypeError, InvalidOperation
            ):
                event.processing_error = (
                    'Callback payment metadata is invalid or incomplete.'
                )
                event.save(update_fields=['processing_error'])
                return False

            if callback_amount != payment.amount:
                event.processing_error = 'Payment amount mismatch.'
                event.save(update_fields=['processing_error'])
                return False

            try:
                expected_phone = format_mpesa_phone(
                    payment.phone_number
                )
            except (ValueError, TypeError):
                event.processing_error = (
                    'Stored payment phone number is invalid.'
                )
                event.save(update_fields=['processing_error'])
                return False

            if callback_phone != expected_phone:
                event.processing_error = 'Payment phone number mismatch.'
                event.save(update_fields=['processing_error'])
                return False

        try:
            query_result = query_stk_push(checkout_id)
        except Exception:
            logger.exception('M-Pesa STK Query verification failed.')
            MpesaCallbackEvent.objects.filter(pk=event_id).update(
                processing_error='Safaricom STK Query could not be completed.'
            )
            return False

        if str(query_result.get('ResponseCode')) != '0':
            error = 'Safaricom did not accept the STK Query.'
            MpesaCallbackEvent.objects.filter(pk=event_id).update(
                processing_error=error
            )
            return False

        if str(query_result.get('ResultCode')) != '0':
            error = 'Safaricom has not confirmed successful payment.'
            MpesaCallbackEvent.objects.filter(pk=event_id).update(
                processing_error=error
            )
            return False

        if query_result.get('CheckoutRequestID') != checkout_id:
            MpesaCallbackEvent.objects.filter(pk=event_id).update(
                processing_error='STK Query checkout ID mismatch.'
            )
            return False

        if query_result.get('MerchantRequestID') != merchant_id:
            MpesaCallbackEvent.objects.filter(pk=event_id).update(
                processing_error='STK Query merchant ID mismatch.'
            )
            return False

        try:
            with transaction.atomic():
                locked_event = (
                    MpesaCallbackEvent.objects
                    .select_for_update()
                    .get(pk=event_id)
                )

                if locked_event.processed:
                    return True

                locked_payment = (
                    TransportPayment.objects
                    .select_for_update()
                    .get(checkout_request_id=checkout_id)
                )

                if locked_payment.status != 'paid':
                    locked_payment.status = 'paid'
                    locked_payment.mpesa_receipt_number = receipt_number
                    locked_payment.result_code = str(callback_result)
                    locked_payment.result_description = str(
                        callback.get('ResultDesc', '')
                    )
                    locked_payment.save(update_fields=[
                        'status', 'mpesa_receipt_number',
                        'result_code', 'result_description', 'updated_at'
                    ])

                locked_event.processed = True
                locked_event.processed_at = timezone.now()
                locked_event.processing_error = ''
                locked_event.save(update_fields=[
                    'processed', 'processed_at', 'processing_error'
                ])

        except (IntegrityError, TransportPayment.DoesNotExist):
            logger.exception('Could not safely save verified M-Pesa payment.')
            return False

        return True

    except MpesaCallbackEvent.DoesNotExist:
        logger.warning('M-Pesa callback event was not found.')
        return False


class MpesaCallbackView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def acknowledge(self, description='Callback received'):
        return Response(
            {'ResultCode': 0, 'ResultDesc': description},
            status=status.HTTP_200_OK
        )

    def post(self, request):
        callback = (
            request.data.get('Body', {}).get('stkCallback', {})
        )
        checkout_id = callback.get('CheckoutRequestID')
        merchant_id = callback.get('MerchantRequestID')

        if not checkout_id:
            logger.warning('M-Pesa callback has no checkout ID.')
            return self.acknowledge()

        try:
            event = MpesaCallbackEvent.objects.create(
                checkout_request_id=str(checkout_id),
                merchant_request_id=str(merchant_id or ''),
                payload=callback,
            )
        except Exception:
            logger.exception('Could not store M-Pesa callback event.')
            return Response(
                {'ResultCode': 1, 'ResultDesc': 'Callback storage failed.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        processed = process_mpesa_callback_event(event.pk)

        if processed:
            return self.acknowledge('Callback processed')

        return self.acknowledge(
            'Callback stored for matching or verification'
        )
