from .models import db, Verification, Post, Reply, Vote, Flag
from datetime import datetime, timezone, timedelta
from sqlalchemy import func, desc
import hashlib
import secrets
import math


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _sha256_hash(value):
    """Hash a value using SHA-256"""
    return hashlib.sha256(value.encode()).hexdigest()


def _generate_pin():
    """Generate 6-digit verification token"""
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])


def haversine_float(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(h), math.sqrt(1 - h))

# ============================================================================
# VERIFICATION SERVICES
# ============================================================================

def create_verification_record(email, device_id):
    """
    Create or update verification record
    Returns: (token, expires_at) tuple
    """
    # TODO: Sprint 1 - US-1.3 (Email Verification Backend)
    token = _generate_pin()
    token_hash = _sha256_hash(token)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    # Check if verification already exists
    verification = Verification.query.filter_by(email=email).first()

    if verification:
        # Update existing
        verification.token = token_hash
        verification.device_id = device_id
        verification.expires_at = expires_at
        verification.verified = False
    else:
        # Create new
        verification = Verification(
            email=email,
            token=token_hash,
            device_id=device_id,
            expires_at=expires_at
        )
        db.session.add(verification)

    db.session.commit()
    return token, expires_at


def confirm_token(email, token):
    """
    Verify token and mark email as verified
    Returns: True if successful, False otherwise
    """
    # TODO: Sprint 1 - US-1.3 (Email Verification Backend)
    verification = Verification.query.filter_by(email=email).first()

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

def verify_device_email(device_id):
    """Check if email is verified"""
    verification = Verification.query.filter_by(device_id=_sha256_hash(device_id)).first()
    return verification and verification.verified, verification.email if verification else None

def authenticate(token: str):
    """Authenticate device by token"""
    if not token or not token.startswith('Bearer '):
        return False
    device_id = token.split(' ')[1]
    return verify_device_email(device_id)[0]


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

    query = Post.query.filter(distance <= radius_km)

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
