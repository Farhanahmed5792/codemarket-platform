import os
from pathlib import Path

# ==========================================
# 1. BASE DIRECTORY PATHS
# ==========================================
BASE_DIR = Path(__file__).resolve().parent.parent

# ==========================================
# 2. SECURITY SETTINGS (Development & Live Mode)
# ==========================================
SECRET_KEY = 'django-insecure-your-secret-key-change-this-in-production'
DEBUG = True
ALLOWED_HOSTS = ['*']  # Allows PythonAnywhere cloud matching link paths

# ==========================================
# 3. INSTALLED APPS CONFIGURATION
# ==========================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Aapka products marketplace application core app
    'products', 
]

# ==========================================
# 4. MIDDLEWARE PIPELINE (WhiteNoise Integrated)
# ==========================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # 👈 Static design crunch production protection handler
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'marketplace.urls'

# ==========================================
# 5. TEMPLATES DIRECTORY PATH LINKING
# ==========================================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Clean system path format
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

WSGI_APPLICATION = 'marketplace.wsgi.application'

# ==========================================
# 6. DATABASE CORE (Default Local Server Storage Engine)
# ==========================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ==========================================
# 7. AUTH PASSWORD VALIDATION MATRIX
# ==========================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==========================================
# 8. INTERNATIONALIZATION & TIMEZONE
# ==========================================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'  # Set to Indian Standard Time (IST)
USE_I18N = True
USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================================
# 9. STATIC & MEDIA FILE ALLOCATIONS SYSTEM (Single Configuration)
# ==========================================
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Media uploads destination routing folder
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# 🔥 PRODUCTION FIX: Securely defining storage backends to prevent InvalidStorageError
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",  # Unlocks safe binary .ZIP/Image file upload saves
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# ==========================================
# 10. THIRD-PARTY CREDENTIALS GATEWAYS (Razorpay APIs)
# ==========================================
RAZORPAY_KEY_ID = 'rzp_test_your_actual_key_id'
RAZORPAY_KEY_SECRET = 'your_actual_key_secret'

# ==========================================
# 11. AUTOMATED EMAIL SYSTEM SETTING (Gmail SMTP Server)
# ==========================================
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # Fixed routing link connection parameters
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'YOUR_BUSINESS_GMAIL@gmail.com'  # 👈 Yahan apna real Gmail daalna
EMAIL_HOST_PASSWORD = 'your_app_password_here'    # 👈 Gmail App Password key code string token here
DEFAULT_FROM_EMAIL = 'CodeMarket Support <YOUR_BUSINESS_GMAIL@gmail.com>'
