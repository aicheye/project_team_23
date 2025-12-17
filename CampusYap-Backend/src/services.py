import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from math import asin, atan2, cos, radians, sin, sqrt

import mailtrap
from flask import current_app
from sqlalchemy import desc, func

from .models import Flag, Post, Reply, Verification, Vote, db

# ============================================================================
# CAMPUS COORDINATES
# ============================================================================

CAMPUS_LOCATIONS = {
    'uwaterloo': {'lat': 43.4723, 'lon': -80.5449, 'name': 'University of Waterloo'},
    'laurier': {'lat': 43.4747, 'lon': -80.5255, 'name': 'Wilfrid Laurier University'}
}

CAMPUS_RADIUS_KM = 10.0

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _sha256_hash(value):
    """Hash a value using SHA-256"""
    return hashlib.sha256(value.encode()).hexdigest()


def _generate_token():
    """Generate 6-digit verification token"""
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])

def _haversine_distance(lat1, lon1, lat2, lon2):
    """
    haversine_distance(lat1, lon1, lat2, lon2)
    Calculate distance between two points on the Earth using the Haversine formula.

    arguments:  lat1, lon1 are coordinates of point 1
                lat2, long2 are coordinates of point 2

    returns: distance in km
    """
    R = 6371.0 # earth radius in km

    # Convert degrees to radians
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    # Here's the formula =-)
    a = sin(dlat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * asin(sqrt(a))

    return (R * c)

def _is_in_geofence(latitude, longitude):
    """
    is_in_geofence(latitude, longitude)
    Checks if user coordinates are within campus bounds.

    arguments: user's position in latitude and longitude
    returns: boolean, depending if the user is in bounds or not
    """
    for campus_key, campus in CAMPUS_LOCATIONS.items():
        distance = _haversine_distance(
            latitude, longitude,
            campus['lat'], campus['lon']
        )
        if (distance <= CAMPUS_RADIUS_KM):
            return True
    return False

def _check_rate_limit(anon_id_hash, model_class, max_count=10, window_hours=1):
    """
    Universal rate limit checker.
    
    Args:
        anon_id_hash: Hashed anonymous user ID
        model_class: The model to check (Post or Reply)
        max_count: Maximum allowed items
        window_hours: Time window in hours
    
    Returns:
        True if under limit, False if exceeded
    """
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=window_hours)
    
    recent_count = db.session.execute(
        db.select(func.count()).select_from(model_class).filter(
            model_class.anon_id == anon_id_hash,
            model_class.created_at >= cutoff_time
        )
    ).scalar()
    
    return recent_count < max_count

class RateLimitExceeded(Exception):
    """Exception raised when rate limit is exceeded"""
    def __init__(self, message, retry_after):
        self.message = message
        self.retry_after = retry_after
        super().__init__(self.message)

# ============================================================================
# VERIFICATION SERVICES
# ============================================================================

def haversine_float(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    h = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return R * 2 * atan2(sqrt(h), sqrt(1 - h))

# ============================================================================
# MORE VERIFICATION SERVICES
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
    device_id_hash = _sha256_hash(device_id)

    token = _generate_token()
    token_hash = _sha256_hash(token)
    expire_minutes = int(current_app.config.get('VERIFICATION_EXPIRE_MINUTES', 15))
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)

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
        verification.created_at = datetime.now(timezone.utc)
        verification.expires_at = expires_at
    else:
        verification = Verification(
            device_id=device_id_hash,
            email=email,
            token=token_hash,
            expires_at=expires_at
        )
        db.session.add(verification)

    db.session.commit()
    return token


def confirm_token(token_plain: str) -> tuple[bool, str] :
    """Validate the provided token (plain), mark email verified and return a session token string.

    Returns (success: bool, message_or_session_token: str)
    """
    token_hash = _sha256_hash(token_plain)
    now = datetime.now(timezone.utc)

    verification = Verification.query.filter_by(token=token_hash).first()
    if not verification:
        return False, 'Invalid token'

    expires_at = verification.expires_at
    expires_at = expires_at.replace(tzinfo=timezone.utc) if expires_at.tzinfo is None else expires_at
    if verification.expires_at and expires_at < now:
        return False, 'Token expired'

    # mark verified
    verification.verified = True
    verification.token = None  # Invalidate token
    db.session.commit()

    return True, str(verification.email)


def verify_device_email(device_id: str):
    """Check if the device has a verified email."""
    device_id_hash = _sha256_hash(device_id)
    verification = db.session.get(Verification, device_id_hash)
    if not verification or not verification.verified:
        return False, None
    return True, verification.email

def authenticate(token: str):
    """Authenticate device by token"""
    if not (token and token.startswith('Bearer ')):
        return False
    device_id = token.split(' ')[1]

    # verify_device_id returns (bool, email)
    # We just need the boolean status
    return verify_device_email(device_id)[0]


# ============================================================================
# POST SERVICES
# ============================================================================

def create_post(anon_id, content, latitude, longitude):
    """
    Create a new post with validation
    Args:
        anon_id: unhashed anonymous id (will be hashed and served buffet style)
        content: Post content (1-200 chars)
        latitude: Post latitude
        longitude: Post longitude

    Returns: Post object on success
    Raises: ValueError for validation features
    """

    anon_id_hash = _sha256_hash(anon_id)

    if not _is_in_geofence(latitude, longitude):
        raise ValueError("Location outside campus.")

    if not _check_rate_limit(anon_id_hash, Post, max_count=10):
        raise RateLimitExceeded("Rate limit exceeded. Maximum 10 posts per hour.", retry_after=3600)

    post = Post(
        anon_id=anon_id_hash,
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

    Args:
        user_lat: User's latitude
        user_lon: User's longitude
        radius_km: Radius in kilometers (default 10)
        sort: 'hot', 'new', or 'top'
        limit: Number of posts to return
        offset: Pagination offset

    Returns: List of Post objects
    """
    # If SQLite in CI, fall back to Python haversine + sorting
    try:
        dialect = db.session.bind.dialect.name if db.session.bind is not None else None
    except Exception:
        dialect = None

    if dialect == 'sqlite':
        candidates = Post.query.filter(Post.hidden == False).all()
        within = [
            p for p in candidates
            if p.latitude is not None and p.longitude is not None and
               haversine_float(user_lat, user_lon, p.latitude, p.longitude) <= radius_km
        ]
        if sort == 'new':
            within.sort(key=lambda p: p.created_at, reverse=True)
        elif sort == 'top':
            within.sort(key=lambda p: (p.score, p.created_at), reverse=True)
        else:
            within.sort(key=lambda p: (p.rank_score, p.created_at), reverse=True)
        return within[offset: offset + limit]

    # MySQL path: compute distance and sorting in SQL
    distance = 6371 * func.acos(
        func.cos(func.radians(user_lat)) *
        func.cos(func.radians(Post.latitude)) *
        func.cos(func.radians(Post.longitude) - func.radians(user_lon)) +
        func.sin(func.radians(user_lat)) *
        func.sin(func.radians(Post.latitude))
    )

    query = Post.query.filter(distance <= radius_km, Post.hidden == False)
    if sort == 'new':
        query = query.order_by(Post.created_at.desc())
    elif sort == 'top':
        query = query.order_by(Post.score.desc(), Post.created_at.desc())
    else:
        query = query.order_by(desc(Post.rank_score), Post.created_at.desc())

    return query.limit(limit).offset(offset).all()


def get_post_by_id(post_id):
    """Get post by ID"""
    # Accept either uuid.UUID or hex string; convert hex string to UUID to satisfy db.Uuid columns
    try:
        if isinstance(post_id, str):
            post_uuid = uuid.UUID(post_id)
        else:
            post_uuid = post_id
    except (ValueError, TypeError):
        return None
    return Post.query.get(post_uuid)


# ============================================================================
# REPLY SERVICES
# ============================================================================

def create_reply(post_id, anon_id, content):
    """
    Create a reply to a post
    Returns: Reply object or None if post doesn't exist
    """
    # Normalize post_id to UUID
    try:
        post_uuid = uuid.UUID(post_id) if isinstance(post_id, str) else post_id
    except (ValueError, TypeError):
        return None
    
    # Use SQLAlchemy 2.0 style (fixes deprecation warnings)
    post = db.session.execute(
        db.select(Post).filter_by(id=post_uuid)
    ).scalar_one_or_none()
    if not post:
        return None
    
    anon_id_hash = _sha256_hash(anon_id)
    
    # Universal rate limit checker
    if not _check_rate_limit(anon_id_hash, Reply, max_count=20):
        raise RateLimitExceeded("Rate limit exceeded. Maximum 20 replies per hour.", retry_after=3600)

    anon_id_hash = _sha256_hash(anon_id)

    reply = Reply(
        post_id=post_uuid,
        anon_id=anon_id_hash,
        content=content
    )

    db.session.add(reply)
    db.session.commit()
    return reply

def get_replies_for_post(post_id):
    """Get all replies for a post"""
    try:
        post_uuid = uuid.UUID(post_id) if isinstance(post_id, str) else post_id
    except (ValueError, TypeError):
        return []
    
    return db.session.execute(
        db.select(Reply).filter_by(post_id=post_uuid).order_by(Reply.created_at.desc())
    ).scalars().all()

# ============================================================================
# VOTE SERVICES
# ============================================================================

def create_or_update_vote(post_id, anon_id, vote_type):
    """
    Create, update, or remove vote on a post
    vote_type: True (upvote), False (downvote), or None (remove vote)
    Returns: Updated post score
    """
    try:
        post_uuid = uuid.UUID(post_id) if isinstance(post_id, str) else post_id
    except (ValueError, TypeError):
        return None

    post = Post.query.get(post_uuid)
    if not post:
        return None

    anon_id_hash = _sha256_hash(anon_id)
    print(post_id)
    print(anon_id_hash)

    # Check if vote exists
    vote = Vote.query.filter_by(post_id=post_uuid, anon_id=anon_id_hash).first()

    # Handle vote removal (vote_type is None)
    if vote_type is None:
        if vote:
            # Remove existing vote and adjust score
            if vote.vote_type:  # Was upvote
                post.score -= 1
            else:  # Was downvote
                post.score += 1
            db.session.delete(vote)
        # If no vote exists and trying to remove, just return current score
        db.session.commit()
        return post.score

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
            post_id=post_uuid,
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
    # Normalize post id
    try:
        post_uuid = uuid.UUID(post_id) if isinstance(post_id, str) else post_id
    except (ValueError, TypeError):
        return False

    post = Post.query.get(post_uuid)
    if not post:
        return False

    anon_id_hash = _sha256_hash(anon_id)

    # Check if already flagged
    existing_flag = Flag.query.filter_by(post_id=post_uuid, anon_id=anon_id_hash).first()
    if existing_flag:
        return False

    # Create flag
    flag = Flag(
        post_id=post_uuid,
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
