
from django.urls import path
from .views import (
    SupplyRequestListCreateView,
    SupplyRequestDecisionView,
)

urlpatterns = [
    path('', SupplyRequestListCreateView.as_view(), name='supply-request-list-create'),

    path(
        '<int:pk>/decision/',
        SupplyRequestDecisionView.as_view(),
        name='supply-request-decision',
    ),
]
