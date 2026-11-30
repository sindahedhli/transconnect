from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.urls import reverse
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Entreprise
from .serializer import EntrepriseSerializer


class EntrepriseViewSet(viewsets.ModelViewSet):
    # JWTAuthentication est appliquée via DEFAULT_AUTHENTICATION_CLASSES (settings.py)
    # IsAuthenticated -> 401 si aucun token valide dans Authorization: Bearer <token>
    permission_classes = [IsAuthenticated]
    queryset = Entreprise.objects.all().order_by('-created_at')
    serializer_class = EntrepriseSerializer


class MeView(APIView):
    """Vue protégée (modèle du cours) : request.user est résolu depuis le claim user_id du JWT."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        return Response({"user_id": u.user_id, "username": u.username, "email": u.email, "role": u.role})


class LoginSerializer(TokenObtainPairSerializer):
    """Login : renvoie access + refresh, plus quelques infos NON sensibles sur l'utilisateur."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = {
            "user_id": self.user.user_id,
            "username": self.user.username,
            "role": self.user.role,
        }
        return data


class LoginView(TokenObtainPairView):
    """POST /api/login/  {"username", "password"} -> {"access", "refresh", "user"} (public)."""
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            response.data["suite"] = (
                "Envoyez l'access dans l'en-tete  Authorization: Bearer <access>  "
                "puis, pour vous deconnecter, POST {logout} avec {{\"refresh\": \"<refresh>\"}} (bouton Logout)."
            ).format(logout=_lien(request, "api_logout"))
            response.data["links"] = {
                "me": _lien(request, "api_me"),
                "logout": _lien(request, "api_logout"),
                "api_root": _lien(request, "api_root"),
            }
        return response


class LogoutView(APIView):
    """POST /api/logout/  {"refresh": "..."}  (public, comme /api/token/blacklist/).
    Le refresh token prouve l'identité : il est mis en blacklist et ne peut plus servir
    à obtenir un nouvel access. (L'access déjà émis reste valide jusqu'à son expiration.)"""
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        refresh = request.data.get("refresh")
        if not refresh:
            return Response({"refresh": ["Ce champ est obligatoire."]}, status=status.HTTP_400_BAD_REQUEST)
        try:
            RefreshToken(refresh).blacklist()
        except TokenError:
            return Response({"detail": "Refresh token invalide ou déjà révoqué."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Déconnexion réussie."}, status=status.HTTP_200_OK)

def _lien(request, nom):
    return request.build_absolute_uri(reverse(nom))

class ApiRootView(APIView):
    """Racine de l'API (publique) : liste tous les liens. Commencez par `login`."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({
            "1_login": _lien(request, "api_login"),
            "2_me (Bearer)": _lien(request, "api_me"),
            "3_logout (refresh)": _lien(request, "api_logout"),
            "token_refresh": _lien(request, "token_refresh"),
            "token_verify": _lien(request, "token_verify"),
            "token_blacklist": _lien(request, "token_blacklist"),
            "entreprises (Bearer)": _lien(request, "entreprise-list"),
            "vehicules (Bearer)": _lien(request, "vehicule-list"),
            "expeditions (Bearer)": _lien(request, "expedition-list"),
            "offres (Bearer)": _lien(request, "offre-list"),
        })
