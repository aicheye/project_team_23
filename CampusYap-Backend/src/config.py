import os
from dotenv import load_dotenv

class Config:
    load_dotenv()  # Load environment variables from a .env file if present

    # Replace with your MySQL credentials and database name
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or ''
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Email configuration
    MAILTRAP_API_KEY = os.environ.get('MAILTRAP_API_KEY') or ''
    MAILTRAP_SANDBOX = False
    MAIL_FROM = 'no-reply@campusyap.com'
