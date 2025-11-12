from flask import Flask, jsonify
from flask_cors import CORS
from .config import Config, DevelopmentConfig
from .models import db

def create_app():
    """Flask Application Factory"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for Android app requests
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Initialize the database with the app
    db.init_app(app)

    with app.app_context():
        # Import routes here to avoid circular imports
        from .routes import init_routes
        init_routes(app)
        
        # Create database tables if they don't exist
        try:
            db.create_all()
        except Exception as e:
            print(f"Error creating database: {e}")
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error" : "Endpoint not found"}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"error" : "Internal server error"}), 500

    return app
