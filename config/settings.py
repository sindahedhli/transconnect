import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
# Secrets : toujours lus depuis l'environnement, jamais versionnés (chapitre 8)
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-key-change-me-in-production-0123456789")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"] if DEBUG else os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "EntreprisesApp", "VehiculesApp", "ExpeditionsApp", "OffresApp",'django_filters','rest_framework',
    'rest_framework_simplejwt.token_blacklist',   # blacklist des refresh tokens (déconnexion côté serveur)
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
AUTH_USER_MODEL = "EntreprisesApp.Utilisateur"
LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Tunis"
USE_TZ = True
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "expeditions:liste"
LOGOUT_REDIRECT_URL = "login"

# --- E-mail (SMTP Gmail) : mot de passe oublié ---
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587          # TLS (pour SSL : port 465, EMAIL_USE_SSL=True, EMAIL_USE_TLS=False)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")  # mot de passe d'application Gmail (variable d'environnement)
DEFAULT_FROM_EMAIL = f"TransConnect <{EMAIL_HOST_USER}>"
PASSWORD_RESET_TIMEOUT = 3600  # le lien expire après 1 h

# Sans identifiants SMTP configurés, les mails s'affichent dans le terminal
if not EMAIL_HOST_PASSWORD:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"


# --- JWT (djangorestframework-simplejwt) ---
from datetime import timedelta

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    # Tout est protégé par défaut (y compris /api/) ; les vues /api/token/* sont publiques par conception
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    # jamais en dur : variable d'environnement JWT_SIGNING_KEY (repli dev = SECRET_KEY, elle-même issue de l'environnement)
    "SIGNING_KEY": os.environ.get("JWT_SIGNING_KEY", SECRET_KEY),
    # Utilisateur personnalisé : la clé primaire est user_id (CharField), pas "id"
    "USER_ID_FIELD": "user_id",
    "USER_ID_CLAIM": "user_id",
}
