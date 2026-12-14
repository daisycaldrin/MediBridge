
from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token


urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('api/accounts/', include('accounts.urls')),
    path('api/accounts/login/', obtain_auth_token, name='login'),

    # Facilities
    path('api/facilities/', include('facilities.urls')),

    # Inventory
    path('api/inventory/', include('inventory.urls')),

    # Supply Requests
    path('api/requests/', include('requests.urls')),

    # Supply Transfers
    path('api/transfers/', include('transfers.urls')),

    path('api/administration/', include('administration.urls')),
]

