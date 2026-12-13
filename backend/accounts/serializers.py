

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction

from rest_framework import serializers

from facilities.models import Facility
from .models import UserProfile


class UserRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    email = serializers.EmailField(required=True)

    facility = serializers.PrimaryKeyRelatedField(
        queryset=Facility.objects.all()
    )

    phone_number = serializers.CharField(
        required=False,
        allow_blank=True
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password',
            'facility',
            'phone_number',
        ]

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )

        return value

    def validate(self, attrs):
        candidate_user = User(
            username=attrs.get('username'),
            first_name=attrs.get('first_name'),
            last_name=attrs.get('last_name'),
            email=attrs.get('email'),
        )

        try:
            validate_password(
                attrs.get('password'),
                user=candidate_user
            )
        except DjangoValidationError as error:
            raise serializers.ValidationError({
                'password': error.messages
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        facility = validated_data.pop('facility')
        phone_number = validated_data.pop('phone_number', '')
        password = validated_data.pop('password')

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        UserProfile.objects.create(
            user=user,
            facility=facility,
            role='staff',
            phone_number=phone_number
        )

        return user

    def to_representation(self, instance):
        data = super().to_representation(instance)

        profile = instance.profile

        data['facility'] = profile.facility.id
        data['phone_number'] = profile.phone_number

        return data
