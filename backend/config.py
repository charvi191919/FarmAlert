import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'farmalert-dev-secret-key-2026')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///farmalert.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'farmalert-jwt-secret-2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    # Twilio Configuration (Optional)
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')

    # Fast2SMS Configuration (RECOMMENDED - FREE, NO PHONE NUMBER NEEDED)
    FAST2SMS_API_KEY = os.environ.get('FAST2SMS_API_KEY', '')

    # EmailJS Configuration (Optional - for email notifications)
    EMAILJS_SERVICE_ID = os.environ.get('EMAILJS_SERVICE_ID', 'service_2no9ocq')
    EMAILJS_TEMPLATE_ID = os.environ.get('EMAILJS_TEMPLATE_ID', 'template_qvj898j')
    EMAILJS_USER_ID = os.environ.get('EMAILJS_USER_ID', 'P7XEGiVKQJ4Te5Fo9')

    # Agmarknet API (for crop prices)
    AGMARKNET_BASE_URL = os.environ.get('AGMARKNET_BASE_URL', 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070')
    AGMARKNET_API_KEY = os.environ.get('AGMARKNET_API_KEY', '').strip()
    AGMARKNET_SAMPLE_API_KEY = os.environ.get(
        'AGMARKNET_SAMPLE_API_KEY',
        '579b464db66ec23bdd000001a01bb4c347834551725e7b4988b357b6'
    ).strip()
    AGMARKNET_LIVE_LIMIT = int(os.environ.get('AGMARKNET_LIVE_LIMIT', '100'))
    AGMARKNET_OPTIONS_LIMIT = int(os.environ.get('AGMARKNET_OPTIONS_LIMIT', '5000'))
