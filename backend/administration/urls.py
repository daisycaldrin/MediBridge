

from django.urls import path

from .views import (
    AdminDashboardView,
    AdminFacilitiesView,
    AdminUsersView,
    AdminInventoryView,
    AdminRequestsView,
    AdminTransfersView,
)

urlpatterns = [
    path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('facilities/', AdminFacilitiesView.as_view(), name='admin-facilities'),
    path('users/', AdminUsersView.as_view(), name='admin-users'),
    path('inventory/', AdminInventoryView.as_view(), name='admin-inventory'),
    path('requests/', AdminRequestsView.as_view(), name='admin-requests'),
    path('transfers/', AdminTransfersView.as_view(), name='admin-transfers'),

]
