import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.getenv("DEBUG", "").lower() == "true"
ALLOWED_HOSTS = [h.strip() for h in os.environ["ALLOWED_HOSTS"].split(",")]
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_TZ = True
LANGUAGE_CODE = "vi"
ROOT_URLCONF = "config.urls"
ASGI_APPLICATION = "config.asgi.application"
INSTALLED_APPS = ["daphne", "channels", "django.contrib.staticfiles"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
}]
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
WHITENOISE_USE_FINDERS = True
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": os.environ["POSTGRES_DB"],
    "USER": os.environ["POSTGRES_USER"],
    "PASSWORD": os.environ["POSTGRES_PASSWORD"],
    "HOST": os.environ["DB_HOST"],
    "PORT": os.environ["DB_PORT"],
    "OPTIONS": {"connect_timeout": 3},
}}
CHANNEL_LAYERS = {"default": {
    "BACKEND": "channels_redis.core.RedisChannelLayer",
    "CONFIG": {"hosts": [{"address": os.environ["REDIS_URL"], "socket_timeout": 15}]},
}}

INSTALLED_APPS += [
    "django.contrib.contenttypes", "django.contrib.auth", "django.contrib.sessions",
    "apps.accounts", "apps.tables", "apps.menu", "apps.reservations",
    "apps.orders", "apps.kitchen", "apps.approvals", "apps.billing", "apps.reports",
]
AUTH_USER_MODEL = "accounts.NhanVien"
AUTHENTICATION_BACKENDS = ["apps.accounts.services.Backend"]
PASSWORD_HASHERS = ["django.contrib.auth.hashers.BCryptSHA256PasswordHasher"]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]
MIDDLEWARE += [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.middleware.user_activity",
]
SESSION_COOKIE_AGE = 1800
SESSION_COOKIE_HTTPONLY = True
LOGIN_URL = "/login/"
TEMPLATES[0]["OPTIONS"] = {"context_processors": ["django.template.context_processors.request"]}

KITCHEN_PRINTER_URI = os.getenv("KITCHEN_PRINTER_URI", "")

VIETQR_BANK_BIN = os.getenv("VIETQR_BANK_BIN", "")
VIETQR_ACCOUNT = os.getenv("VIETQR_ACCOUNT", "")
