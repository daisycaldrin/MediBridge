
from rest_framework import serializers

from .models import Facility


class FacilitySerializer(serializers.ModelSerializer):

    class Meta:
        model = Facility

        fields = [
            'id',
            'name',
            'facility_type',
            'registration_number',
            'county',
            'town',
            'address',
            'phone_number',
            'email',
        ]

        read_only_fields = [
            'id',
        ]

