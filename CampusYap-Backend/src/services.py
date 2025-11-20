from .models import db, Verification, Post, Reply, Vote, Flag
from datetime import datetime, timezone, timedelta
from sqlalchemy import func, desc
from math import *
import hashlib
import secrets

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


def _generate_pin():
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

def _check_rate_limit(anon_id_hash, max_posts=10, window_hours=1):
    """
    check_rate_limit()
    Checks if a user has exceeded their post rate limit.

    arguments:
    anon_id_hash: hashed anonymous id
    max_posts = maximum posts allowed, default is 10
    window_hours = time window in hours, default is 1hr

    returns: True/False depending on the time limit
    """
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=window_hours)
    recent_posts = Post.query.filter(
        Post.anon_id == anon_id_hash,
        Post.created_at >= cutoff_time
    ).count()

    return (recent_posts < max_posts)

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
# VERIFICATION SERVICES
# ============================================================================

def create_verification_record(email, device_id):
    """
    Create or update verification record anchored to the device_id.
    Returns: (token, expires_at) tuple
    """
    token = _generate_pin()
    token_hash = _sha256_hash(token)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
    device_id_hash = _sha256_hash(device_id)

    # If a user verifies with an email already on *another* device,
    # we "move" the email by deleting the old device's record.
    # This allows a user to verify a new phone, for example.
    old_verification = Verification.query.filter_by(email=email).first()
    if old_verification and old_verification.device_id != device_id_hash:
        db.session.delete(old_verification)
        db.session.commit() # Commit the deletion

    # Find the verification record by its primary key (device_id_hash)
    verification = Verification.query.get(device_id_hash)

    if verification:
        # Update existing record for this device
        verification.email = email
        verification.token = token_hash
        verification.expires_at = expires_at
        verification.verified = False
    else:
        # Create new record for this device
        verification = Verification(
            device_id=device_id_hash,
            email=email,
            token=token_hash,
            expires_at=expires_at,
            verified=False # Start as unverified
        )
        db.session.add(verification)

    db.session.commit()
    return token, expires_at


def confirm_token(device_id, token):
    """
    Verify token for a specific device_id
    Returns: True if successful, False otherwise
    """
    device_id_hash = _sha256_hash(device_id)

    # Find the record by its Primary Key
    verification = Verification.query.get(device_id_hash)

    if not verification:
        return False

    # Check token match
    token_hash = _sha256_hash(token)
    if verification.token != token_hash:
        return False

    # Check expiry
    if datetime.now(timezone.utc) > verification.expires_at:
        return False

    # Mark as verified
    verification.verified = True
    verification.token = None  # Clear token after use
    db.session.commit()

    return True

def verify_device_id(device_id):
    """Check if device is verified"""
    # Use .get() for Primary Key lookup, it's faster
    verification = Verification.query.get(_sha256_hash(device_id))
    return (verification and verification.verified, verification.email if verification else None)

def authenticate(token: str):
    """Authenticate device by token"""
    if not (token and token.startswith('Bearer ')):
        return False
    device_id = token.split(' ')[1]

    # verify_device_id returns (bool, email)
    # We just need the boolean status
    return verify_device_id(device_id)[0]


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
        longitutde: Post longitude

    Returns: Post object on success
    Raises: ValueError for validation features
    """

    anon_id_hash = _sha256_hash(anon_id)

    if not _is_in_geofence(latitude, longitude):
        raise ValueError("Location outside campus.")

    if not _check_rate_limit(anon_id_hash):
        raise ValueError("Too many posts. You can post a maximum of 10 times per hour.")

    post = Post(
        anon_id=_sha256_hash(anon_id),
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
    # Haversine distance calculation
    distance = 6371 * func.acos(
        func.cos(func.radians(user_lat)) *
        func.cos(func.radians(Post.latitude)) *
        func.cos(func.radians(Post.longitude) - func.radians(user_lon)) +
        func.sin(func.radians(user_lat)) *
        func.sin(func.radians(Post.latitude))
    )

    query = Post.query.filter(distance <= radius_km, Post.hidden==False)

    # US-2.6, server-side sorting and index, refer to routes.py to see how this is used
    if sort == 'new':
        query = query.order_by(Post.created_at.desc())
    elif sort == 'top':
        query = query.order_by(Post.score.desc(), Post.created_at.desc())

    else:  # 'hot'
        # Use sqlalchemy.desc() on the hybrid attribute to ensure a SQL expression is produced
        query = query.order_by(desc(Post.rank_score), Post.created_at.desc())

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
        anon_id=_sha256_hash(anon_id),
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

    anon_id_hash = _sha256_hash(anon_id)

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

    anon_id_hash = _sha256_hash(anon_id)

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
