
from rest_framework import generics, permissions
from .models import Facility
from .serializers import FacilitySerializer


class FacilityListView(generics.ListAPIView):
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer
    permission_classes = [permissions.AllowAny]
