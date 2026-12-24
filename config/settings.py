import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = (
    os.environ.get("SECRET_KEY")
    or os.environ.get("DJANGO_SECRET_KEY")
    or "django-insecure-new-breeze-development-only"
)
DEBUG = (
    os.environ.get("DEBUG")
    or os.environ.get("DJANGO_DEBUG")
    or "1"
).lower() in {"1", "true", "yes", "on"}
ALLOWED_HOSTS = [
    host.strip()
    for host in (
        os.environ.get("ALLOWED_HOSTS")
        or os.environ.get("DJANGO_ALLOWED_HOSTS")
        or "localhost,127.0.0.1,testserver"
    ).split(",")
    if host.strip()
]
for host in (".onrender.com", ".vercel.app"):
    if host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(host)

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'tailor_shop',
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

ROOT_URLCONF = 'config.urls'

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
                'config.context_processors.shop_details',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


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


LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True

USE_TZ = True


STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': (
            'django.contrib.staticfiles.storage.StaticFilesStorage'
            if DEBUG
            else 'whitenoise.storage.CompressedManifestStaticFilesStorage'
        ),
    },
}
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

SHOP_NAME = "New Breeze Tailors"
SHOP_PHONE_DISPLAY = "+91 90952 30553"
SHOP_PHONE_NUMBER = "919095230553"
SHOP_PHONE_LINK = "tel:+919095230553"
SHOP_WHATSAPP_NUMBER = "919095230553"
SHOP_WHATSAPP_MESSAGE = "Hello, I would like to enquire about your tailoring services."
SHOP_ADDRESS = "176, Bazaar Street, Old Bus Stand, Polur, Tamil Nadu 606803"
SHOP_HOURS = "Mon – Sat: 9:00 AM – 9:00 PM | Sun: 9:00 AM – 1:00 PM"
SHOP_MAP_URL = "https://maps.app.goo.gl/YsuXsEL4rwQ38skq5"
SHOP_MAP_QUERY = f"{SHOP_NAME}, {SHOP_ADDRESS}"
SHOP_CURRENCY_SYMBOL = os.environ.get("SHOP_CURRENCY_SYMBOL", "₹")
SHOP_CURRENCY_CODE = os.environ.get("SHOP_CURRENCY_CODE", "INR")

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
