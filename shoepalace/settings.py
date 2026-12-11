import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = 'django-insecure-$z!xrw+qb91py0(-!4ta*)cxtp4g1t9j0%n6iz8)+))f*bkv85'
DEBUG = False
ALLOWED_HOSTS = ['127.0.0.1', 'localhost', '.ngrok-free.app', '.ngrok-free.dev', '.ngrok.app', '.ngrok.io',
                 'shoe-palace.onrender.com']

CSRF_TRUSTED_ORIGINS = [
    'https://*.ngrok-free.app',
    'https://*.ngrok-free.dev',
    'https://*.ngrok.app',
    'https://*.ngrok.io',
    'https://shoe-palace.onrender.com',  # <--- Added for live site
]

INSTALLED_APPS = [
    # --- CRITICAL: Cloudinary must be above staticfiles ---
    'cloudinary_storage',

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'cloudinary',  # <--- Added

    'app.apps.AppConfig',
    'orders',
]

MIDDLEWARE = [

    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

]

ROOT_URLCONF = 'shoepalace.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'shoepalace.wsgi.application'

DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{os.path.join(BASE_DIR, 'db.sqlite3')}"
    )
}
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Nairobi'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

EMAIL_BACKEND = "anymail.backends.resend.EmailBackend"
ANYMAIL = {
    "RESEND_API_KEY": os.environ.get("RESEND_API_KEY"),
}
DEFAULT_FROM_EMAIL = "onboarding@resend.dev"

# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# DEFAULT_FROM_EMAIL = 'noahchepkonga1@gmail.com'
# EMAIL_HOST_USER = 'noahchepkonga1@gmail.com'  # <--- Your Gmail address
# EMAIL_HOST_PASSWORD = 'srzdzammrbaxeoju' # <--- The 16-letter App Password (no spaces)

# M-Pesa (Daraja)
MPESA_ENV = os.environ.get('MPESA_ENV', 'sandbox')
MPESA_CONSUMER_KEY = os.environ.get('MPESA_CONSUMER_KEY', '')
MPESA_CONSUMER_SECRET = os.environ.get('MPESA_CONSUMER_SECRET', '')
MPESA_SHORTCODE = os.environ.get('MPESA_SHORTCODE', '1527375')
MPESA_TILL_NUMBER = os.environ.get('MPESA_TILL_NUMBER', '1996324')
MPESA_PASSKEY = os.environ.get('MPESA_PASSKEY', '')
MPESA_CALLBACK_URL = os.environ.get('MPESA_CALLBACK_URL', '')

# Where to redirect users who need to log in
LOGIN_URL = 'login'

# Where to send them after a successful login (if no 'next' parameter is provided)
LOGIN_REDIRECT_URL = 'catalog:product_list'

JAZZMIN_SETTINGS = {
    # Title & Branding
    "site_title": "ShoePalace Admin",
    "site_header": "ShoePalace",
    "site_brand": "👟 ShoePalace",
    "welcome_sign": "Welcome to the ShoePalace Dashboard",
    "copyright": "ShoePalace Ltd",

    # Sidebar & Navigation
    "show_sidebar": True,
    "navigation_expanded": True,
    "order_with_respect_to": ["app", "auth", "orders"],

    # UI Tweaks
    "changeform_format": "horizontal_tabs",  # Makes forms look like tabs
    "custom_css": "admin/custom_admin.css",  # If you want to keep your extra CSS
}

# --- CLOUDINARY CONFIGURATION ---
CLOUDINARY_STORAGE = {
    'CLOUD_NAME': 'q52mckmr',
    'API_KEY': '169814851643131',
    'API_SECRET': 'EXAOb4S6pV1eWx6FeEKbfucF7z0',
}

DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
MEDIA_URL = '/media/'  # <--- ADDED THIS LINE
# --------------------------------