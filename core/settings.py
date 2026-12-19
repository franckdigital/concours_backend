"""
Django settings for core project.

https://docs.djangoproject.com/en/4.2/ref/settings/
"""

import os
from datetime import timedelta
from pathlib import Path

import pymysql
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

pymysql.install_as_MySQLdb()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Charger les variables d'environnement depuis le fichier .env, à côté de manage.py
# (non suivi par Git, voir .env.example)
load_dotenv(BASE_DIR / '.env')


def env_requise(nom):
    """Lit une variable secrète ; refuse de démarrer si elle est absente"""
    if nom not in os.environ:
        raise ImproperlyConfigured(
            f"Variable {nom} manquante : ajoutez-la au fichier .env (modèle : .env.example)."
        )
    return os.environ[nom]


# ===========================================
# Sécurité
# ===========================================

SECRET_KEY = env_requise('DJANGO_SECRET_KEY')

# Désactivé par défaut : mettre DEBUG=True dans le .env local uniquement
DEBUG = os.environ.get('DEBUG', 'False').strip().lower() == 'true'

# Liste séparée par des virgules dans le .env
ALLOWED_HOSTS = [
    hote.strip()
    for hote in os.environ.get(
        'ALLOWED_HOSTS',
        'api-concours.numerix.digital,localhost,127.0.0.1,10.0.2.2,192.168.1.5',
    ).split(',')
    if hote.strip()
]

# Nginx termine le HTTPS et transmet le protocole d'origine à Django
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Cookies : HTTPS obligatoire en production
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False  # Doit être False pour permettre l'accès depuis JavaScript

CSRF_TRUSTED_ORIGINS = [
    'https://api-concours.numerix.digital',
    'https://concours.numerix.digital',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://0.0.0.0:3000',
    'http://localhost:3001',
    'http://127.0.0.1:3001',
    'http://localhost:3002',
    'http://127.0.0.1:3002',
]


# ===========================================
# Applications et middlewares
# ===========================================

AUTH_USER_MODEL = 'prepaconcours.Utilisateur'  # Utilisateur personnalisé

INSTALLED_APPS = [
    'corsheaders',
    'prepaconcours',
    'rest_framework',
    # 'rest_framework_simplejwt.token_blacklist',  # Désactivé temporairement
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

MIDDLEWARE = [
    'core.cors.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'


# ===========================================
# Base de données
# ===========================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'concours'),
        'USER': os.environ.get('DB_USER', 'root'),
        'PASSWORD': env_requise('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# https://docs.djangoproject.com/en/4.2/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ===========================================
# Mots de passe
# ===========================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# ===========================================
# API REST et JWT
# ===========================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=24),    # Durée de validité du token d'accès (24 heures)
    'REFRESH_TOKEN_LIFETIME': timedelta(days=30),    # Durée de validité du refresh token (30 jours)
    'ROTATE_REFRESH_TOKENS': True,                   # Génère un nouveau refresh token à chaque rafraîchissement
    'BLACKLIST_AFTER_ROTATION': True,                # Met à la liste noire les anciens tokens après rotation
    'UPDATE_LAST_LOGIN': True,                       # Met à jour le last_login de l'utilisateur
    'AUTH_HEADER_TYPES': ('Bearer', 'JWT'),          # Types d'en-tête d'autorisation acceptés
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',        # Nom de l'en-tête d'autorisation
    'USER_ID_FIELD': 'id',                           # Champ utilisé comme identifiant utilisateur
    'USER_ID_CLAIM': 'user_id',                      # Claim JWT pour l'ID utilisateur
    'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'JTI_CLAIM': 'jti',
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=60),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=30),

    # Personnalisation des sérialiseurs
    'TOKEN_OBTAIN_SERIALIZER': 'prepaconcours.serializers.CustomTokenObtainPairSerializer',
    'TOKEN_REFRESH_SERIALIZER': 'rest_framework_simplejwt.serializers.TokenRefreshSerializer',
    'TOKEN_VERIFY_SERIALIZER': 'rest_framework_simplejwt.serializers.TokenVerifySerializer',
    'TOKEN_BLACKLIST_SERIALIZER': 'rest_framework_simplejwt.serializers.TokenBlacklistSerializer',
}


# ===========================================
# CORS (voir aussi core/cors.py)
# ===========================================

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_PRIVATE_NETWORK = True
CORS_PREFLIGHT_MAX_AGE = 86400  # 24 heures

CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'x-request-id',
    'cache-control',
    'pragma',
]

CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

CORS_EXPOSE_HEADERS = [
    'Content-Type',
    'Content-Length',
    'Content-Disposition',
    'X-Content-Type-Options',
    'Authorization',
    'X-Request-ID',
    'X-CSRFToken',
    'access-control-allow-credentials',
    'access-control-allow-origin',
]


# ===========================================
# Services externes
# ===========================================

# OpenAI
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')

# URL de base de l'application
APP_BASE_URL = os.environ.get('APP_BASE_URL', 'https://api-concours.numerix.digital').rstrip('/')

# CinetPay (API v1, voir prepaconcours/cinetpay.py) : clé sk_test_ = paiements fictifs, sk_live_ = réels.
# Sans mot de passe, le serveur démarre mais les paiements sont refusés.
CINETPAY_API_KEY = env_requise('CINETPAY_API_KEY')
CINETPAY_API_PASSWORD = os.environ.get('CINETPAY_API_PASSWORD', '')
CINETPAY_RETURN_URL = f'{APP_BASE_URL}/api/paiement/retour/'
CINETPAY_NOTIFY_URL = f'{APP_BASE_URL}/api/paiement/webhook/'

# Email (SMTP Gmail)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_TIMEOUT = 15  # secondes ; sinon une panne de messagerie bloque le serveur
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', 'franckalain.digital@gmail.com')
EMAIL_HOST_PASSWORD = env_requise('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = f'Prépa Concours CI <{EMAIL_HOST_USER}>'


# ===========================================
# Langue et fuseau horaire
# ===========================================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# ===========================================
# Fichiers statiques et médias
# ===========================================

# Servis par Nginx en production
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
