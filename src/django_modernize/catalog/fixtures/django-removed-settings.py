#//@ python: 3.12
#//@ django: 6.1
#//@ as: settings.py
"""Settings for a project migrating from Django 3.2 to 6.1."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

USE_L10N = True  #~ django-removed-settings
USE_TZ = True  #~ django-removed-settings
CSRF_COOKIE_MASKED = True  #~ django-removed-settings
PASSWORD_RESET_TIMEOUT_DAYS = 3  #~ django-removed-settings
DEFAULT_FILE_STORAGE = "storages.backends.s3.S3Boto3Storage"  #~ django-removed-settings
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"  #~ django-removed-settings
ADMINS = [("Admin", "admin@example.com")]  #~ django-removed-settings
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.SHA1PasswordHasher",  #~ django-removed-settings
]
SESSION_SERIALIZER = "django.contrib.sessions.serializers.PickleSerializer"  #~ django-removed-settings
DEBUG = True
