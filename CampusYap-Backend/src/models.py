from flask_sqlalchemy import SQLAlchemy

# Initialize the database connector
db = SQLAlchemy()


# --- Verification Model ---
class Verifications(db.Model):
    device = db.Column(db.String(128), primary_key=True, nullable=False)
    email = db.Column(db.String(128), unique=True, nullable=False)
    # SHA-256 hex digest is 64 characters
    token = db.Column(db.String(64), nullable=False)
    verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    # Set expiry explicitly from application code; leave nullable=False but no DB-side interval expression
    expires_at = db.Column(db.DateTime, nullable=False)

    def __repr__(self):
        return f'<Verification {self.email} - Verified: {self.verified}>'

# --- Add Other Models Below ---
# class UserModel(db.Model):
#     ...
