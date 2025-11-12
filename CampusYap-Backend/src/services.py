from .models import db, Verifications
from datetime import datetime, timedelta, UTC
import secrets
import hashlib
import mailtrap
from flask import current_app


# --- Verification services ---

def _hash_token(token: str) -> str:
    """Return the SHA-256 hex digest of the token."""
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def generate_pin() -> str:
    """Generate a 6-digit numeric token as a zero-padded string."""
    return f"{secrets.randbelow(10 ** 6):06d}"


def send_verification_email(email: str, token: str) -> None:
    """Send the verification token to the provided email using SMTP settings from config.

    Falls back to logging the token if SMTP is not configured.
    """
    app = current_app._get_current_object()

    client = mailtrap.MailtrapClient(
        token=app.config.get("MAILTRAP_API_KEY"),
        sandbox=app.config.get("MAILTRAP_SANDBOX")
    )

    mail_from = app.config.get('MAIL_FROM')

    subject = 'Your CampusYap verification code'
    body = f'Your CampusYap code is: {token}\nIt expires in {app.config.get("VERIFICATION_EXPIRE_MINUTES", 15)} minutes.'

    if not client:
        app.logger.warning('Mailtrap client failed to initialize - verification token for %s: %s', email, token)
        return

    try:
        mail = mailtrap.Mail(
            sender=mailtrap.Address(email=mail_from, name='CampusYap Support'),
            to=[mailtrap.Address(email=email)],
            subject=subject,
            text=body
        )
        client.send(mail)
        app.logger.info('Sent verification email to %s', email)
    except Exception as e:
        app.logger.exception('Failed to send verification email: %s', e)
        # Do not raise - delivery failures should not break endpoint; token still stored


def create_verification_record(device_id: str, email: str) -> str:
    """Create or update a Verification record for device+email, return the plaintext token.

    Stores the hashed token and expiry in the DB.
    """
    device_id_hash = _hash_token(device_id)

    token = generate_pin()
    token_hash = _hash_token(token)
    expire_minutes = int(current_app.config.get('VERIFICATION_EXPIRE_MINUTES', 15))
    expires_at = datetime.now(UTC) + timedelta(minutes=expire_minutes)

    # Upsert behavior: try to find existing by device or email
    verification = None
    if device_id_hash:
        verification = Verifications.query.get(device_id_hash)
    if not verification:
        verification = Verifications.query.filter_by(email=email).first()

    if verification:
        verification.device_id = device_id_hash
        verification.email = email
        verification.token = token_hash
        verification.verified = False
        verification.created_at = datetime.now(UTC)
        verification.expires_at = expires_at
    else:
        verification = Verifications(device_id=device_id_hash, email=email, token=token_hash,
                                     verified=False, created_at=datetime.now(UTC), expires_at=expires_at)
        db.session.add(verification)

    db.session.commit()
    return token


def confirm_token(token_plain: str) -> tuple[bool, str]:
    """Validate the provided token (plain), mark email verified and return a session token string.

    Returns (success: bool, message_or_session_token: str)
    """
    token_hash = _hash_token(token_plain)
    now = datetime.now(UTC)

    verification = Verifications.query.filter_by(token=token_hash).first()
    if not verification:
        return False, "Invalid token"

    expires_at = verification.expires_at
    expires_at = expires_at.replace(tzinfo=UTC) if expires_at.tzinfo is None else expires_at
    if verification.expires_at and expires_at < now:
        return False, "Token expired"

    # mark verified
    verification.verified = True
    db.session.commit()

    return True, str(verification.device_id)  # Using device as session token for simplicity


def verify_device_email(device_id: str):
    """Check if the device has a verified email."""
    device_id_hash = _hash_token(device_id)
    verification = Verifications.query.get(device_id_hash)
    if not verification or not verification.verified:
        return False, None
    return True, verification.email

# --- Add Other Services Below ---
# def get_user_by_email(email):
#     ...
