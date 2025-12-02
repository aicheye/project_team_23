from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
import uuid
from sqlalchemy import CheckConstraint, UniqueConstraint, Index, event, func
from sqlalchemy.ext.hybrid import hybrid_property

# Initialize the database connector
db = SQLAlchemy()

# --- Example Model --- 
# Replace this with your actual data models
"""
class ExampleModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # --- Placeholder Fields ---
    # Replace these with the actual fields for your model.
    # e.g., for a User, you might have:
    # email = db.Column(db.String(120), unique=True, nullable=False)

    placeholder_name = db.Column(db.String(100), nullable=False)
    placeholder_value = db.Column(db.Integer, default=0)

    def __repr__(self):
        return f'<ExampleModel {self.placeholder_name}>'
"""


# --- We have 6-7 Models =) ---
# class UserModel(db.Model):
#     ...

# ============================================================================
# VERIFICATION MODEL
# ============================================================================

class Verification(db.Model):
    __tablename__ = 'verifications'
    device_id = db.Column(db.String(64), primary_key=True, nullable=False)  # Hashed HHID (SHA-256)
    email = db.Column(db.String(120), nullable=False, index=True)
    token = db.Column(db.String(64), nullable=True)  # SHA-256 key
    verified = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "email LIKE '%@uwaterloo.ca' OR email LIKE '%@mylaurier.ca'",
            name='valid_email_domain'
        ),
        UniqueConstraint('email', name='one_email_per_device')
    )

    def __repr__(self):
        return (f'<Verification device={self.device[:8]} email={self.email} verified={self.verified}')


# ============================================================================
# POST MODEL
# ============================================================================

class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, nullable=False)
    anon_id = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=False)
    latitude = db.Column(db.Float, nullable=True)  # round to 2 dp
    longitude = db.Column(db.Float, nullable=True)
    score = db.Column(db.Integer, default=0, nullable=False)
    flag_count = db.Column(db.Integer, default=0, nullable=False)
    hidden = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships (SQL special)
    replies = db.relationship('Reply', backref='post', cascade='all, delete-orphan', lazy=True)
    votes = db.relationship('Vote', backref='post', cascade='all, delete-orphan', lazy=True)
    flags = db.relationship('Flag', backref='post', cascade='all, delete-orphan', lazy=True)

    # Constraints
    __table_args__ = (
        CheckConstraint('LENGTH(content) > 0 AND LENGTH(content) <= 200', name='post_content_length'),
        CheckConstraint('score >= -1000 AND score <= 1000', name='score_bounds'),
        CheckConstraint('latitude >= -90 AND latitude <= 90', name='latitude_bounds'),
        CheckConstraint('longitude >= -180 AND longitude <= 180', name='longitude_bounds'),
        
        # Optimized composite indexes
        Index('idx_hidden_created', 'hidden', 'created_at'),
        Index('idx_hidden_score', 'hidden', 'score', 'created_at'),
        Index('idx_location', 'latitude', 'longitude'),
    )

    @property
    def reply_count(self):
        """Computed property: number of replies"""
        return len(self.replies)

    @hybrid_property
    def rank_score(self):
        hours_since_created = (datetime.now(timezone.utc) - self.created_at).total_seconds() / 3600
        return self.score - (0.1 * hours_since_created)

    @rank_score.expression
    def rank_score(self):
        seconds_since_created = func.unix_timestamp(func.now()) - func.unix_timestamp(self.created_at)
        hours_since_created = seconds_since_created / 3600
        return self.score - (0.1 * hours_since_created)

    def __repr__(self):
        return (f'<Post {self.id} score={self.score} flags={self.flag_count} hidden={self.hidden}>')


# ============================================================================
# REPLY MODEL
# ============================================================================

class Reply(db.Model):
    __tablename__ = 'replies'

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, nullable=False)
    post_id = db.Column(db.Uuid, db.ForeignKey('posts.id', ondelete='CASCADE'), nullable=False)
    anon_id = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Constraints
    __table_args__ = (
        CheckConstraint('LENGTH(content) > 0 AND LENGTH(content) <= 200', name='reply_content_length'),
    )

    def __repr__(self):
        return (f'<Reply {self.id} post_id={self.post_id}>')


# ============================================================================
# VOTE MODEL
# ============================================================================

class Vote(db.Model):
    __tablename__ = 'votes'

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, nullable=False)
    post_id = db.Column(db.Uuid, db.ForeignKey('posts.id', ondelete='CASCADE'), nullable=False)
    anon_id = db.Column(db.String(128), nullable=False)
    vote_type = db.Column(db.Boolean, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Constraints
    __table_args__ = (
        CheckConstraint("vote_type IN (0, 1)", name='valid_vote_type'),
        UniqueConstraint('post_id', 'anon_id', name='one_vote_per_user'),
    )

    def __repr__(self):
        return (f'<Vote {self.id} post_id={self.post_id} type={self.vote_type}>')


# ============================================================================
# FLAG MODEL
# ============================================================================

class Flag(db.Model):
    __tablename__ = 'flags'

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, nullable=False)
    post_id = db.Column(db.Uuid, db.ForeignKey('posts.id', ondelete='CASCADE'), nullable=False)
    anon_id = db.Column(db.String(128), nullable=False)
    reason = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Constraints
    __table_args__ = (
        CheckConstraint(
            "reason IN ('spam', 'indecency', 'illegal', 'other')",
            name='valid_flag_reason'
        ),
        UniqueConstraint('post_id', 'anon_id', name='one_flag_per_user'),
    )

    def __repr__(self):
        return f'<Flag {self.id} post_id={self.post_id} reason={self.reason}>'

# ============================================================================
# TIMEZONE (DO NOT CHANGE)
# ============================================================================

def _ensure_timezone(target, context):
    for field in ("created_at", "updated_at", "expires_at"):
        dt = getattr(target, field, None)
        if isinstance(dt, datetime) and dt.tzinfo is None:
            setattr(target, field, dt.replace(tzinfo=timezone.utc))


for model in [Post, Reply, Vote, Flag, Verification]:
    event.listen(model, "load", _ensure_timezone)
