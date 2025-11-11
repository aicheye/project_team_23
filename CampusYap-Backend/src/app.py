from flask import Flask
from src.config import Config
from src.models import db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize the database with the app
    db.init_app(app)

    with app.app_context():
        # Import routes here to avoid circular imports
        from src.routes import init_routes
        init_routes(app)

        # Create database tables if they don't exist
        db.create_all()

    return app
