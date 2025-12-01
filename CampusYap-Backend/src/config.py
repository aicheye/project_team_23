import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from a .env file if present


class Config:
    """Flask Configuration Classes"""
    PRODUCTION = os.getenv('PRODUCTION', 'False').lower() in ('true', '1', 't')

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///fallback.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True if not PRODUCTION else False

    # Email configuration
    MAILTRAP_API_KEY = os.environ.get('MAILTRAP_API_KEY') or ''
    MAILTRAP_SANDBOX = False
    MAIL_FROM = 'no-reply@campusyap.com'

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_ECHO = False