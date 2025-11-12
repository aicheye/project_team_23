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
        device_id = (data.get('device_id') or '').strip()

        if not email:
            return jsonify({"error": "Missing required email parameter"}), 400
        if not device_id:
            return jsonify({'error': 'Missing required device_id parameter'}), 400

        # basic email format check
        if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
            return jsonify({"error": "Invalid email format"}), 400

        domain = email.split('@')[-1]
        if domain not in ALLOWED_DOMAINS:
            return jsonify({"error": "Invalid email domain"}), 403

        # create DB record and get plaintext token
        try:
            token = create_verification_record(device_id=device_id, email=email)
        except Exception as e:
            current_app.logger.exception('Failed to create verification record')
            return jsonify({"error": f"Failed to create verification: {str(e)}"}), 500

        # attempt to send email (may simply log in dev)
        try:
            send_verification_email(email=email, token=token)
        except Exception:
            # send_verification_email is resilient and logs failures; don't leak details
            current_app.logger.exception('Error sending verification email')

        return jsonify({"message": "Verification code sent if email is valid"}), 200

    @app.route('/api/confirm/<token>', methods=['GET'])
    def api_confirm(token):
        """Confirm a plaintext 6-digit token. On success, returns a session token."""
        token = (token or '').strip()
        if not token or not re.match(r'^\d{6}$', token):
            return jsonify({"error": "Invalid token format"}), 400

        success, result = confirm_token(token)
        if not success:
            if result == 'Token expired':
                return jsonify({"error": result}), 403
            return jsonify({"error": result}), 400

        # confirm successful
        return jsonify({
            "message": "Email verified successfully",
            "verified": True
        }), 200

    @app.route('/api/verify/<device_id>', methods=['GET'])
    def api_check_verification(device_id):
        """Check if the device has a verified email."""
        device_id = (device_id or '').strip()
        if not device_id:
            return jsonify({"error": "Missing required device_id parameter"}), 400

        verification = verify_device_email(device_id)

        if not verification:
            return jsonify({
                "message": "Device not verified",
                "email": None,
                "verified": False
            }), 200

        verified, email = verification

        if not verified:
            return jsonify({
                "message": "Device not verified",
                "email": None,
                "verified": False
            }), 200

        return jsonify({
            "message": "Device verified",
            "email": email,
            "verified": verified
        }), 200
