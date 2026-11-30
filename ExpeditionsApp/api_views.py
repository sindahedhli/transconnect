from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Expedition
from .serializer import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    # JWTAuthentication est appliquée via DEFAULT_AUTHENTICATION_CLASSES (settings.py)
    # IsAuthenticated -> 401 si aucun token valide dans Authorization: Bearer <token>
    permission_classes = [IsAuthenticated]
    queryset = Expedition.objects.all().order_by('-created_at')
    serializer_class = ExpeditionSerializer
