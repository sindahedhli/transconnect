from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Vehicule
from .serializer import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    # JWTAuthentication est appliquée via DEFAULT_AUTHENTICATION_CLASSES (settings.py)
    # IsAuthenticated -> 401 si aucun token valide dans Authorization: Bearer <token>
    permission_classes = [IsAuthenticated]
    queryset = Vehicule.objects.all().order_by('-created_at')
    serializer_class = VehiculeSerializer
