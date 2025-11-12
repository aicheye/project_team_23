from flask import request, jsonify, current_app
from .services import create_verification_record, send_verification_email, confirm_token, verify_device_email
import re

ALLOWED_DOMAINS = {'uwaterloo.ca', 'mylaurier.ca'}


def init_routes(app):
    @app.route('/')
    def index():
        return 'Hello, World!'

    @app.route('/api/verify', methods=['POST'])
    def api_verify():
        """Accepts JSON {"email": ..., "device": ...} and sends a 6-digit verification code to the email.

        Validates email domain, stores hashed token and expiry, and attempts to send email.
        """
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        device = (data.get('device') or '').strip()

        if not email:
            return jsonify({'error': 'email is required'}), 400
        if not device:
            return jsonify({'error': 'device identifier is required'}), 400

        # basic email format check
        if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
            return jsonify({'error': 'invalid email format'}), 400

        domain = email.split('@')[-1]
        if domain not in ALLOWED_DOMAINS:
            return jsonify({'error': 'email domain not allowed'}), 403

        # create DB record and get plaintext token
        try:
            token = create_verification_record(device=device, email=email)
        except Exception:
            current_app.logger.exception('Failed to create verification record')
            return jsonify({'error': 'internal error creating verification record'}), 500

        # attempt to send email (may simply log in dev)
        try:
            send_verification_email(email=email, token=token)
        except Exception:
            # send_verification_email is resilient and logs failures; don't leak details
            current_app.logger.exception('Error sending verification email')

        return jsonify({'message': 'verification code sent if email is valid'}), 200

    @app.route('/api/confirm/<token>', methods=['GET'])
    def api_confirm(token):
        """Confirm a plaintext 6-digit token. On success, returns a session token."""
        token = (token or '').strip()
        if not token or not re.match(r'^\d{6}$', token):
            return jsonify({'error': 'invalid token format'}), 400

        success, result = confirm_token(token)
        if not success:
            if result == 'Token expired':
                return jsonify({'error': result}), 403
            return jsonify({'error': result}), 400

        # result is the session token
        return jsonify({'session_token': result}), 200

    @app.route('/api/verify/<device>', methods=['GET'])
    def api_check_verification(device):
        """Check if the device has a verified email."""
        device = (device or '').strip()
        if not device:
            return jsonify({'error': 'device identifier is required'}), 400

        verification = verify_device_email(device)
        if not verification:
            return jsonify({'verified': False}), 200

        return jsonify({'verified': verification.verified}), 200
