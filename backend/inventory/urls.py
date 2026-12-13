
from django.urls import path
from .views import InventoryListCreateView, AvailableInventoryListView

urlpatterns = [
    path('available/', AvailableInventoryListView.as_view(), name='available-inventory'),
    path('', InventoryListCreateView.as_view(), name='inventory-list-create'),
]
