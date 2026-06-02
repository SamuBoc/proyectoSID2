"""
Django settings for UniPlan (config project).

Persistencia políglota:
- PostgreSQL (Supabase) vía Django ORM   -> tablas institucionales (read-only) + tablas up_*
- MongoDB (Atlas) vía pymongo            -> documentos de eventos e inscripciones

Las credenciales se leen de variables de entorno (.env). Hay defaults locales
para desarrollo. Ver UPLOAD.md para el detalle de qué subir a Supabase/Atlas.
"""

from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Carga .env si existe (no es obligatorio: hay defaults locales)
load_dotenv(BASE_DIR / ".env")


def env(key, default=None):
    return os.environ.get(key, default)


# ---------------------------------------------------------------------------
# Seguridad / debug
# ---------------------------------------------------------------------------
SECRET_KEY = env("DJANGO_SECRET_KEY", "django-insecure-dev-key-change-in-prod-uniplan")
DEBUG = env("DJANGO_DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]

# Orígenes confiables para CSRF (necesario con HTTPS detrás de un proxy, p.ej. Render).
# Se toman de DJANGO_CSRF_TRUSTED_ORIGINS (lista separada por comas, con esquema https://).
CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in env("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()
]

# Render expone el dominio público del servicio en esta variable. Lo añadimos
# automáticamente para no tener que escribirlo a mano tras crear el servicio.
RENDER_HOST = env("RENDER_EXTERNAL_HOSTNAME")
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_HOST}")

# --- Endurecimiento solo en producción (no afecta el desarrollo local) ---
if not DEBUG:
    # Render (y la mayoría de PaaS) terminan TLS en un proxy y reenvían este header.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# ---------------------------------------------------------------------------
# Apps
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # UniPlan
    "accounts",
    "institutional",
    "events",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoise sirve los estáticos en producción (DEBUG=False) sin un CDN aparte.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# ---------------------------------------------------------------------------
# Base de datos relacional: PostgreSQL (Supabase) o sqlite local de respaldo
# ---------------------------------------------------------------------------
# Si SUPABASE_HOST está definido usamos PostgreSQL; si no, sqlite local para
# que la app arranque sin credenciales (útil para revisar plantillas).
if env("SUPABASE_HOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("SUPABASE_DB", "postgres"),
            "USER": env("SUPABASE_USER", "postgres"),
            "PASSWORD": env("SUPABASE_PASSWORD", ""),
            "HOST": env("SUPABASE_HOST"),
            "PORT": env("SUPABASE_PORT", "5432"),
            # Supabase pooler (puerto 6543) NO admite conexiones persistentes.
            # Con el pooler de transacciones deja CONN_MAX_AGE=0.
            "CONN_MAX_AGE": int(env("DB_CONN_MAX_AGE", "0")),
            "OPTIONS": {
                "sslmode": env("DB_SSLMODE", "require"),
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# ---------------------------------------------------------------------------
# MongoDB (Atlas) — pymongo directo
# ---------------------------------------------------------------------------
MONGODB_URI = env("MONGODB_URI", "mongodb://localhost:27017/")
MONGODB_DB = env("MONGODB_DB", "uniplan")


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "events:catalog"
LOGOUT_REDIRECT_URL = "accounts:login"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 6}},
]


# ---------------------------------------------------------------------------
# Internacionalización
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Estáticos
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# WhiteNoise: comprime los estáticos y les pone hash para cache-busting.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
