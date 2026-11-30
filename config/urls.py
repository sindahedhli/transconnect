from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from django.views.generic import RedirectView
from EntreprisesApp.views import InscriptionView
from EntreprisesApp.api_views import EntrepriseViewSet, MeView, LoginView, LogoutView, ApiRootView
from VehiculesApp.api_views import VehiculeViewSet
from ExpeditionsApp.api_views import ExpeditionViewSet
from OffresApp.api_views import OffreViewSet
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
    TokenBlacklistView,
)

router = DefaultRouter()
router.register('entreprises', EntrepriseViewSet)
router.register('vehicules', VehiculeViewSet)
router.register('expeditions', ExpeditionViewSet)
router.register('offres', OffreViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", ApiRootView.as_view(), name="api_root"),          # racine publique : tous les liens
    path("api/login/", LoginView.as_view(), name="api_login"),     # login -> access + refresh
    path("api/logout/", LogoutView.as_view(), name="api_logout"),  # logout -> blacklist du refresh
    path("api/me/", MeView.as_view(), name="api_me"),
    path('api/', include (router.urls)),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),      # login -> access + refresh
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),     # refresh -> nouvel access
    path("api/token/verify/", TokenVerifyView.as_view(), name="token_verify"),        # vérifie la validité d'un token
    path("api/token/blacklist/", TokenBlacklistView.as_view(), name="token_blacklist"),  # logout : invalide le refresh
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("mot-de-passe-oublie/", auth_views.PasswordResetView.as_view(
        template_name="registration/password_reset_form.html",
        email_template_name="registration/password_reset_email.txt",
        html_email_template_name="registration/password_reset_email.html",
        subject_template_name="registration/password_reset_subject.txt",
    ), name="password_reset"),
    path("mot-de-passe-oublie/envoye/", auth_views.PasswordResetDoneView.as_view(
        template_name="registration/password_reset_done.html"), name="password_reset_done"),
    path("reinitialiser/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="registration/password_reset_confirm.html"), name="password_reset_confirm"),
    path("reinitialiser/termine/", auth_views.PasswordResetCompleteView.as_view(
        template_name="registration/password_reset_complete.html"), name="password_reset_complete"),
    path("inscription/", InscriptionView.as_view(), name="inscription"),
    path("entreprises/", include("EntreprisesApp.urls")),
    path("vehicules/", include("VehiculesApp.urls")),
    path("expeditions/", include("ExpeditionsApp.urls")),
    path("offres/", include("OffresApp.urls")),
    path("", RedirectView.as_view(pattern_name="expeditions:liste")),
]
