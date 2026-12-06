"""Development settings."""
from .base import *  # noqa: F401,F403

DEBUG = True

# Dev/preview: terima semua host (termasuk URL tunnel localhost.run / cloudflare).
# JANGAN pakai ini di prod — prod.py dipakai di Docker.
ALLOWED_HOSTS = ["*"]

# CSRF buat form POST lewat tunnel / IP publik preview
CSRF_TRUSTED_ORIGINS = [
    "https://*.lhr.life",
    "https://*.localhost.run",
    "https://*.trycloudflare.com",
    "https://*.ngrok-free.app",
    "http://165.246.34.42:8000",
    "http://165.246.34.42",
]

# Email ke console pas dev
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
