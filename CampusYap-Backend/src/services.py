from .models import db, Verification, Post, Reply, Vote, Flag
from datetime import datetime, UTC, timedelta
import hashlib
import secrets
import mailtrap
from flask import current_app


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _hash_token(token: str) -> str:
    """Return the SHA-256 hex digest of the token."""
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def _generate_token():
    """Generate 6-digit verification token"""
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])


# ============================================================================
# VERIFICATION SERVICES
# ============================================================================

def send_verification_email(email: str, token: str) -> None:
    """Send the verification token to the provided email using SMTP settings from config.

    Falls back to logging the token if SMTP is not configured.
    """
    app = current_app._get_current_object()

    client = mailtrap.MailtrapClient(
        token=current_app.config.get("MAILTRAP_API_KEY"),
        sandbox=current_app.config.get("MAILTRAP_SANDBOX")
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

    token = _generate_token()
    token_hash = _hash_token(token)
    expire_minutes = int(current_app.config.get('VERIFICATION_EXPIRE_MINUTES', 15))
    expires_at = datetime.now(UTC) + timedelta(minutes=expire_minutes)

    # Upsert behavior: try to find existing by device or email
    verification = None
    if device_id_hash:
        verification = Verification.query.get(device_id_hash)
    if not verification:
        verification = Verification.query.filter_by(email=email).first()

    if verification:
        verification.device_id = device_id_hash
        verification.email = email
        verification.token = token_hash
        verification.verified = False
        verification.created_at = datetime.now(UTC)
        verification.expires_at = expires_at
    else:
        verification = Verification(device_id=device_id_hash, email=email, token=token_hash,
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

    verification = Verification.query.filter_by(token=token_hash).first()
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
    verification = Verification.query.get(device_id_hash)
    if not verification or not verification.verified:
        return False, None
    return True, verification.email


# ============================================================================
# POST SERVICES
# ============================================================================

def create_post(anon_id, content, latitude, longitude):
    """
    Create a new post
    Returns: Post object
    """
    # TODO: Sprint 1 - US-1.4 (Create Post Endpoint)
    post = Post(
        anon_id=_hash_token(anon_id),
        content=content,
        latitude=round(latitude, 2),  # Privacy: round to 2 decimals
        longitude=round(longitude, 2),
        score=0
    )

    db.session.add(post)
    db.session.commit()

    return post


def get_posts_by_location(user_lat, user_lon, radius_km=10, sort='hot', limit=20, offset=0):
    """
    Get posts within radius of user location
    TODO: Sprint 2 - UC-2 (Location-Based Feed) - YOUR JOB!

    Args:
        user_lat: User's latitude
        user_lon: User's longitude
        radius_km: Radius in kilometers (default 10)
        sort: 'hot', 'new', or 'top'
        limit: Number of posts to return
        offset: Pagination offset

    Returns: List of Post objects
    """
    # PLACEHOLDER - Implement Haversine distance formula here
    # For now, just return all non-hidden posts
    query = Post.query.filter_by(hidden=False)

    # TODO: Add geolocation filtering (Haversine formula)
    # TODO: Add sorting logic

    if sort == 'new':
        query = query.order_by(Post.created_at.desc())
    elif sort == 'top':
        query = query.order_by(Post.score.desc(), Post.created_at.desc())
    else:  # 'hot'
        # TODO: Implement rank_score sorting
        query = query.order_by(Post.created_at.desc())

    posts = query.limit(limit).offset(offset).all()
    return posts


def get_post_by_id(post_id):
    """Get post by ID"""
    return Post.query.get(post_id)


# ============================================================================
# REPLY SERVICES
# ============================================================================

def create_reply(post_id, anon_id, content):
    """
    Create a reply to a post
    Returns: Reply object or None if post doesn't exist
    """
    # TODO: Sprint 3 - US-3.4 (Reply Backend)
    post = Post.query.get(post_id)
    if not post:
        return None

    reply = Reply(
        post_id=post_id,
        anon_id=_hash_token(anon_id),
        content=content
    )

    db.session.add(reply)
    db.session.commit()

    return reply


def get_replies_for_post(post_id):
    """Get all replies for a post"""
    return Reply.query.filter_by(post_id=post_id).order_by(Reply.created_at.asc()).all()


# ============================================================================
# VOTE SERVICES
# ============================================================================

def create_or_update_vote(post_id, anon_id, vote_type):
    """
    Create or update vote on a post
    vote_type: True (upvote) or False (downvote)
    Returns: Updated post score
    """
    # TODO: Sprint 3 - US-3.1 (Voting Backend)
    post = Post.query.get(post_id)
    if not post:
        return None

    anon_id_hash = _hash_token(anon_id)

    # Check if vote exists
    vote = Vote.query.filter_by(post_id=post_id, anon_id=anon_id_hash).first()

    if vote:
        # Update existing vote
        if vote.vote_type == vote_type:
            # Same vote, no change
            return post.score

        # Change vote (adjust score by ±2)
        old_vote = vote.vote_type
        vote.vote_type = vote_type

        if old_vote:  # Was upvote, now downvote
            post.score -= 2
        else:  # Was downvote, now upvote
            post.score += 2
    else:
        # Create new vote
        vote = Vote(
            post_id=post_id,
            anon_id=anon_id_hash,
            vote_type=vote_type
        )
        db.session.add(vote)

        # Update score
        if vote_type:  # Upvote
            post.score += 1
        else:  # Downvote
            post.score -= 1

    # Check auto-hide threshold
    if post.score <= -5:
        post.hidden = True

    db.session.commit()
    return post.score


# ============================================================================
# FLAG SERVICES
# ============================================================================

def create_flag(post_id, anon_id, reason):
    """
    Flag a post for moderation
    Returns: True if successful, False if already flagged
    """
    # TODO: Sprint 4 - US-4.1 (Flag/Report Backend)
    post = Post.query.get(post_id)
    if not post:
        return False

    anon_id_hash = _hash_token(anon_id)

    # Check if already flagged
    existing_flag = Flag.query.filter_by(post_id=post_id, anon_id=anon_id_hash).first()
    if existing_flag:
        return False

    # Create flag
    flag = Flag(
        post_id=post_id,
        anon_id=anon_id_hash,
        reason=reason
    )
    db.session.add(flag)

    # Increment flag count
    post.flag_count += 1

    # Auto-hide if threshold reached
    if post.flag_count >= 3:
        post.hidden = True

    db.session.commit()
    return True


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def initialize_database():
    """Create all tables"""
    db.create_all()


def seed_test_data():
    """Seed database with test data (already in migrations.py)"""
    pass
