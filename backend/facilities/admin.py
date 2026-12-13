from django.contrib import admin
from .models import Facility


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'facility_type',
        'county',
        'town',
        'phone_number',
        'email',
    )

    search_fields = (
        'name',
        'registration_number',
        'county',
        'town',
    )

    list_filter = (
        'facility_type',
        'county',
    )