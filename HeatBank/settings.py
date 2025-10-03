"""
Django settings for HeatBank project.

For more information on this file, see
https://docs.djangoproject.com/en/1.7/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/1.7/ref/settings/
"""

# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
import os
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
PROJECT_PATH = os.path.realpath(os.path.dirname(__file__))
PYTH_DIR="/home/bwtw022/"
# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/1.7/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY      = '0x&e6#s!z4t%!caln=74u2%+r2is!b3ga8sz()#h91k9lwu09h'
GOOGLE_RECAPTCHA_SECRET_KEY = '6Ld17lUUAAAAAFJmLVP1kW9A9byq6SYlOBaLhj9D'
# SECURITY WARNING: don't run with debug turned on in production!
DEBUG           = True
TEMPLATE_DEBUG  = True
ALLOWED_HOSTS   = []
# Application definition
# TEMPLATE_DIRS = (
#     os.path.join(BASE_DIR, 'hb', 'templates'),
#     os.path.join(BASE_DIR, 'champ', 'template'),
#     os.path.join(BASE_DIR, 'etherm','templates'),
# )
INSTALLED_APPS = (
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'hb',
    'champ',
    'mathfilters',
    'etherm',
)

MIDDLEWARE_CLASSES = (
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.auth.middleware.SessionAuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
)

ROOT_URLCONF = 'HeatBank.urls'
WSGI_APPLICATION = 'HeatBank.wsgi.application'
# Database
# https://docs.djangoproject.com/en/1.7/ref/settings/#databases
DATABASES = {

        'default': {
            'ENGINE'   : 'django.db.backends.mysql',
            'NAME'     : 'heatbank',
            'USER'     : 'root',
            'PASSWORD' : 'blue@1234',
            'HOST'     : 'localhost',   # Or an IP Address that your DB is hosted on
            'PORT'     : '3306',
    }
}

EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = 'smtp.bizmail.yahoo.com'
EMAIL_HOST_USER     = 'santosh@bwesglobal.com'
EMAIL_HOST_PASSWORD = 'fpetorwhonxwlhik'
EMAIL_PORT          = 465
EMAIL_USE_SSL       = True


# Internationalization
# https://docs.djangoproject.com/en/1.7/topics/i18n/
LANGUAGE_CODE   = 'en-us'
TIME_ZONE       = 'UTC'
USE_I18N        = True
USE_L10N        = True
USE_TZ          = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/1.7/howto/static-files/
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "static"),
    '/home/bwtw022/chm/champ/static/',
    '/home/bwtw022/chm/etherm/static/',

]
STATIC_URL = '/static/'
STATIC_URL_CHAMP = '/champ/static/'
STATIC_ROOT=os.path.join(BASE_DIR,"hb/static")
WEATHER_PATH="/home/bwtw022/Data/WeatherDatav2/"
ROB_PATH=os.path.join(BASE_DIR,"Data/reports")
CHP_PATH=os.path.join(BASE_DIR,"hb/CHP_UPLOAD/")
