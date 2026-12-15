
from django.urls import path

from .views import (
    AdminDashboardView,
    AdminFacilitiesView,
    AdminUsersView,
    AdminUserRoleUpdateView,
    AdminInventoryView,
    AdminRequestsView,
    AdminTransfersView,
)

urlpatterns = [
    path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('facilities/', AdminFacilitiesView.as_view(), name='admin-facilities'),
    path('users/', AdminUsersView.as_view(), name='admin-users'),
    path(
        'users/<int:user_id>/role/',
        AdminUserRoleUpdateView.as_view(),
        name='admin-user-role-update'
    ),
    path('inventory/', AdminInventoryView.as_view(), name='admin-inventory'),
    path('requests/', AdminRequestsView.as_view(), name='admin-requests'),
    path('transfers/', AdminTransfersView.as_view(), name='admin-transfers'),
]