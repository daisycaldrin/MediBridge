import os
import hmac

from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status

from .models import TransportPayment, MpesaCallbackEvent
from .mpesa import query_stk_push


class MpesaDiagnosticView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request, payment_id):
        expected_key = os.getenv("MPESA_DIAGNOSTIC_KEY", "")
        supplied_key = request.headers.get(
            "X-MPESA-DIAGNOSTIC-KEY", ""
        )

        if not expected_key or not hmac.compare_digest(
            expected_key, supplied_key
        ):
            return Response(
                {"error": "Unauthorized"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            payment = TransportPayment.objects.get(pk=payment_id)
        except TransportPayment.DoesNotExist:
            return Response(
                {"error": "Payment not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        checkout_id = payment.checkout_request_id

        events = MpesaCallbackEvent.objects.filter(
            checkout_request_id=checkout_id
        ) if checkout_id else MpesaCallbackEvent.objects.none()

        callback_report = [
            {
                "event_id": event.pk,
                "processed": event.processed,
                "processing_error": event.processing_error,
                "created_at": event.created_at,
            }
            for event in events
        ]

        query_report = {"attempted": False}

        if checkout_id:
            query_report["attempted"] = True
            try:
                result = query_stk_push(checkout_id)
                query_report.update({
                    "success_response": (
                        str(result.get("ResponseCode")) == "0"
                    ),
                    "response_code": result.get("ResponseCode"),
                    "response_description": result.get(
                        "ResponseDescription"
                    ),
                    "result_code": result.get("ResultCode"),
                    "result_description": result.get("ResultDesc"),
                    "checkout_matches": (
                        result.get("CheckoutRequestID") == checkout_id
                    ),
                    "merchant_matches": (
                        result.get("MerchantRequestID")
                        == payment.merchant_request_id
                    ),
                })
            except Exception as error:
                query_report["error"] = type(error).__name__

        phone = payment.phone_number or ""
        masked_phone = (
            phone[:4] + "****" + phone[-2:]
            if len(phone) >= 6 else "Unavailable"
        )

        return Response({
            "payment_id": payment.pk,
            "transfer_id": payment.transfer_id,
            "amount": str(payment.amount),
            "payment_status": payment.status,
            "phone_number": masked_phone,
            "checkout_id_saved": bool(checkout_id),
            "merchant_id_saved": bool(payment.merchant_request_id),
            "result_code": payment.result_code,
            "result_description": payment.result_description,
            "callbacks_found": len(callback_report),
            "callbacks": callback_report,
            "safaricom_stk_query": query_report,
            "checked_at": timezone.now(),
        })