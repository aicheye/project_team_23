import os
from dotenv import load_dotenv

class Config:
    load_dotenv()  # Load environment variables from a .env file if present
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-secret-key'
    # Replace with your MySQL credentials and database name
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'mysql+pymysql://user:password@localhost/campusyap'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
