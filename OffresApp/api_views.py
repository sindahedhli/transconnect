from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Offre
from .serializer import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    # JWTAuthentication est appliquée via DEFAULT_AUTHENTICATION_CLASSES (settings.py)
    # IsAuthenticated -> 401 si aucun token valide dans Authorization: Bearer <token>
    permission_classes = [IsAuthenticated]
    queryset = Offre.objects.all().order_by('-created_at')
    serializer_class = OffreSerializer
