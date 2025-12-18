import os

from dotenv import load_dotenv

load_dotenv()  # Load environment variables from a .env file if present


class Config:
    """Flask Configuration Classes"""
    PRODUCTION = os.getenv('PRODUCTION', 'False').lower() in ('true', '1', 't')

    # Database configuration
    # Prefer explicit DATABASE_URL; otherwise, build from MYSQL_* env vars if present.
    _ENV_DATABASE_URL = os.environ.get('DATABASE_URL')
    if _ENV_DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = _ENV_DATABASE_URL
    else:
        MYSQL_HOST = os.environ.get('MYSQL_HOST')
        MYSQL_DB = os.environ.get('MYSQL_DATABASE')
        MYSQL_USER = os.environ.get('MYSQL_USER')
        MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD')
        if MYSQL_HOST and MYSQL_DB and MYSQL_USER is not None:
            # Default port 3306 if not provided via host
            SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD or ''}@{MYSQL_HOST}/{MYSQL_DB}"
        else:
            # Final fallback for local dev without MySQL (not used in CI as per request)
            SQLALCHEMY_DATABASE_URI = 'sqlite:///fallback.db'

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
