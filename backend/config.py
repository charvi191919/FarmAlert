import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'farmalert-dev-secret-key-2026')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///farmalert.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'farmalert-jwt-secret-2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')

    # EmailJS Configuration
    EMAILJS_SERVICE_ID = os.environ.get('EMAILJS_SERVICE_ID', '')
    EMAILJS_TEMPLATE_ID = os.environ.get('EMAILJS_TEMPLATE_ID', '')
    EMAILJS_USER_ID = os.environ.get('EMAILJS_USER_ID', '')

    # Agmarknet API
    AGMARKNET_BASE_URL = os.environ.get('AGMARKNET_BASE_URL', 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070')
    AGMARKNET_API_KEY = os.environ.get('AGMARKNET_API_KEY', '')
