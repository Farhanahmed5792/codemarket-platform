import os
from pathlib import Path

# 1. Base Directory Paths
BASE_DIR = Path(__file__).resolve().parent.parent

# 2. Security Settings (Development Mode)
SECRET_KEY = 'django-insecure-your-secret-key-change-this-in-production'
DEBUG = True
ALLOWED_HOSTS = ['*']

# 3. Installed Apps Configuration
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Aapka products marketplace app
    'products', 
]

# 4. Middleware Pipeline
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # 👈 Yeh line SecurityMiddleware ke theek niche add karein
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'marketplace.urls'

# 5. Templates Directory Connection (DIRS Configuration Fixed)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')], # 👈 Yeh main HTML link hai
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

# 6. Database (Default local SQLite for development)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# 7. Password Validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# 8. Internationalization & Timezone
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata' # IST time set kiya hai
USE_I18N = True
USE_TZ = True

# 9. Default Primary Key Field Type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 10. Static Design Assets Setup (CSS/JS/Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]

# 11. Media Upload Pipeline (Sellers' Project ZIP Files Storage)
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Razorpay API Credentials (Test Mode)
RAZORPAY_KEY_ID = 'rzp_test_your_actual_key_id'
RAZORPAY_KEY_SECRET = 'your_actual_key_secret'

# settings.py ke bilkul bottom par paste karein
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
# ✉️ AUTOMATED EMAIL SYSTEM CONFIGURATION (Gmail SMTP)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = '://gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'YOUR_BUSINESS_GMAIL@gmail.com' # 👈 Yahan apna real Gmail daalna
EMAIL_HOST_PASSWORD = 'your_app_password_here'   # 👈 Google se App Password generate karke yahan lagega
DEFAULT_FROM_EMAIL = 'CodeMarket Support <YOUR_BUSINESS_GMAIL@gmail.com>'
