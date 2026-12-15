from django.urls import path

from .views import (
    SupplyTransferListView,
    SupplyTransferCreateView,
    SupplyTransferStatusView,
    TransportPaymentInitiateView,
)
from .payment_status import TransportPaymentStatusView
from .callbacks import MpesaCallbackView
from .mpesa_diagnostics import MpesaDiagnosticView

urlpatterns = [
    path('', SupplyTransferListView.as_view(), name='transfer-list'),
    path('create/', SupplyTransferCreateView.as_view(), name='transfer-create'),
    path('<int:pk>/status/', SupplyTransferStatusView.as_view(), name='transfer-status'),
    path('<int:pk>/pay/', TransportPaymentInitiateView.as_view(), name='transport-payment-initiate'),
    path('<int:pk>/payment-status/', TransportPaymentStatusView.as_view(), name='transport-payment-status'),
    path('mpesa/callback/', MpesaCallbackView.as_view(), name='mpesa-callback'),
    path('diagnostics/mpesa/<int:payment_id>/', MpesaDiagnosticView.as_view(), name='mpesa-diagnostics'),
]
