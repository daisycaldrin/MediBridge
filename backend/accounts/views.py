

import logging

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .serializers import UserRegistrationSerializer

logger = logging.getLogger(__name__)


class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except Exception:
            logger.exception("MEDIBRIDGE REGISTRATION ERROR")
            raise


class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)

        if profile is None:
            return Response(
                {'error': 'User profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            'id': request.user.id,
            'username': request.user.username,
            'facility_id': profile.facility.id,
            'facility_name': profile.facility.name,
            'role': profile.role,
        })

