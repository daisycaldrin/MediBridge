
from django.urls import path

from .views import (
    SupplyTransferListView,
    SupplyTransferCreateView,
    SupplyTransferStatusView,
)

urlpatterns = [
    path(
        '',
        SupplyTransferListView.as_view(),
        name='transfer-list'
    ),
    path(
        'create/',
        SupplyTransferCreateView.as_view(),
        name='transfer-create'
    ),
    path(
        '<int:pk>/status/',
        SupplyTransferStatusView.as_view(),
        name='transfer-status'
    ),
]

