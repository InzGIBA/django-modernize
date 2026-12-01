"""Settings for a project migrating from Django 3.2 to 6.1."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

PASSWORD_RESET_TIMEOUT = 3 * 60 * 60 * 24  # 3 day(s)
DEFAULT_FILE_STORAGE = "storages.backends.s3.S3Boto3Storage"
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
ADMINS = [("Admin", "admin@example.com")]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.SHA1PasswordHasher",
]
SESSION_SERIALIZER = "django.contrib.sessions.serializers.JSONSerializer"
DEBUG = True
