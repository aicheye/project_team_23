import os
import platform
import re
import sys
from datetime import datetime, timezone

import git
from flask import current_app, jsonify, request
from sqlalchemy import text

from .models import db
from .services import (
    RateLimitExceeded,
    authenticate,
    confirm_token,
    create_flag,
    create_or_update_vote,
    create_post,
    create_reply,
    create_verification_record,
    get_post_by_id,
    get_posts_by_location,
    get_replies_for_post,
    haversine_float,
    send_verification_email,
    verify_device_email,
)

ALLOWED_DOMAINS = {'uwaterloo.ca', 'mylaurier.ca'}


def init_routes(app):
    """Initialize all API routes"""

    # ========================================================================
    # HEALTH CHECK
    # ========================================================================

    @app.route('/')
    def index():
        """Health check endpoint"""
        repo = git.Repo(os.getcwd().replace('/CampusYap-Backend', ''))

        return jsonify({
            "service": "CampusYap API",
            "python": sys.version,
            "platform": platform.platform(),
            "git": {
                "branch": repo.active_branch.name,
                "commit": repo.head.commit.hexsha,
                "commit message": repo.head.commit.message.strip(),
                "author": repo.head.commit.author.name,
                "timestamp": datetime.fromtimestamp(repo.head.commit.committed_date, timezone.utc).isoformat()
            },
            "status": "running",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }), 200

    @app.route('/api/health')
    def health():
        """Detailed health check"""
        try:
            # Test database connection
            db.session.execute(text('SELECT 1'))
            db_status = "connected"
        except Exception as e:
            db_status = f"error: {str(e)}"

        return jsonify({
            "status": "healthy",
            "database": db_status,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }), 200

    # ========================================================================
    # VERIFICATION ENDPOINTS (Sprint 1 - US-1.3)
    # ========================================================================

    @app.route('/api/verify', methods=['POST'])
    def request_verification():
        """
        Request email verification
        Body: {
            "email": "user@uwaterloo.ca",
            "device_id": "device HHID"
        }
        Returns: 200 with status message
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
    def confirm_verification(token):
        """"
        Confirm email verification with token
        Returns: 200 with verification status
        """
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
            "email": result,
            "verified": success
        }), 200

    @app.route('/api/verify/<device_id>', methods=['GET'])
    def check_email_verification(device_id):
        """
        Check if email is verified for a device
        Returns: 200 with verification status
        """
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

    # ========================================================================
    # POST ENDPOINTS (Sprint 1 - US-1.4, US-1.5)
    # ========================================================================

    @app.route('/api/post', methods=['POST'])
    def create_new_post():
        """
        Create a new post
        Authentication: Bearer device_id
        Body: {
            "content": "Post content",
            "latitude": 43.4723,
            "longitude": -80.5449
        }
        Returns: 201 with post data
        """
        auth = request.headers.get('Authorization')
        if not auth or not auth.startswith('Bearer '):
            return jsonify({"error": "Unauthorized: Missing auth token"}), 401

        device_id = auth.split(' ')[1]
        verified, email = verify_device_email(device_id)
        if not verified:
           return jsonify({"error": "Device not verified"}), 401

        data = request.get_json()
        required = ['content', 'longitude', 'latitude']

        # Validate required fields
        for field in required:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400

        content = data['content'].strip()

        try:
            latitude = float(data['latitude'])
            longitude = float(data['longitude'])
        except (ValueError, TypeError):
            return jsonify({"error" : "Invalid coordinates"}), 400

        # Validate content length
        if len(content) == 0 or len(content) > 200:
            return jsonify({"error": "Content must be 1-200 characters"}), 400

        # Validate coordinates
        if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            return jsonify({"error": "Invalid coordinates"}), 400

        # TODO: Validate location within campus radius (Sprint 2)
        # For now, accept all coordinates

        try:
            post = create_post(device_id, content, latitude, longitude)

            return jsonify({
                "message": "Post created successfully",
                "post": {
                    "id": post.id,
                    "content": post.content,
                    "latitude": post.latitude,
                    "longitude": post.longitude,
                    "score": post.score,
                    "created_at": post.created_at.isoformat(),
                    "reply_count": post.reply_count
                }
            }), 201

        except ValueError as ve: # Catch validation errors from service
            # ADDED: map “Location outside campus.” validation to 403
            error_message = str(ve)
            if "Location outside campus." in error_message:
                return jsonify({"error": error_message}), 403

            return jsonify({"error": error_message}), 400

            # ORIGINAL LINE (kept to respect “don’t change existing code”)
            return jsonify({"error": str(ve)}), 400
        except RateLimitExceeded as rle:
            response = jsonify({"error": rle.message})
            response.headers['Retry-After'] = str(rle.retry_after)
            return response, 429
        except Exception as e:
            return jsonify({"error": f"Failed to create post: {str(e)}"}), 500



    # --- ADDED ROUTE ---
    @app.route('/api/posts', methods=['GET'])
    def get_posts():
        """
        Get posts near user location
        Authentication: Bearer device_id
        Query Params:
            "lat": 43.4723,
            "lon": -80.5449,
            "sort": "hot", "new", or "top" (default: "hot"),
            "limit": number of posts (default: 20),
            "offset": pagination offset (default: 0)
        """
        auth = request.headers.get('Authorization')
        if not authenticate(auth):
            return jsonify({"error": "Unauthorized"}), 401

        # Get query parameters
        try:
            lat = float(request.args.get('lat'))
            lon = float(request.args.get('lon'))
        except (TypeError, ValueError):
            return jsonify({"error": "Missing or invalid lat/lon parameters"}), 400

        # Calculuate distance from campus centers
        waterloo_dist = haversine_float(lat, lon, 43.4723, -80.5449)
        laurier_dist = haversine_float(lat, lon, 43.4747, -80.5255)
        if waterloo_dist > 10 and laurier_dist > 10:
            return jsonify({"error": "User outside campus boundaries"}), 403

        sort = request.args.get('sort', 'hot')
        limit = int(request.args.get('limit', 20))
        offset = int(request.args.get('offset', 0))

        # Validate sort option
        if sort not in ['hot', 'new', 'top']:
            return jsonify({"error": "Invalid sort option. Use 'hot', 'new', or 'top'"}), 400

        # Validate limit
        if limit < 1 or limit > 100:
            return jsonify({"error": "Limit must be between 1 and 100"}), 400

        try:
            # We call the imported service function here
            posts = get_posts_by_location(lat, lon, radius_km=10, sort=sort, limit=limit, offset=offset)

            # Format response
            posts_data = []
            for post in posts:
                posts_data.append({
                    "id": str(post.id),
                    "content": post.content,
                    "latitude": post.latitude,
                    "longitude": post.longitude,
                    "score": post.score,
                    "reply_count": post.reply_count,
                    "created_at": post.created_at.isoformat(),
                    "rank_score": getattr(post, 'rank_score', None) # Use getattr for safety
                })

            return jsonify({
                "posts": posts_data,
                "count": len(posts_data),
                "sort": sort,
                "limit": limit,
                "offset": offset
            }), 200

        except Exception as e:
            current_app.logger.exception('Failed to fetch posts')
            return jsonify({"error": f"Failed to fetch posts: {str(e)}"}), 500

    # --- ADDED ROUTE ---
    @app.route('/api/post/<post_id>', methods=['GET'])
    def get_post(post_id):
        """
        Get a single post by ID
        Authentication: Bearer device_id
        Returns: 200 with post data
        """
        auth = request.headers.get('Authorization')
        if not authenticate(auth):
            return jsonify({"error": "Unauthorized"}), 401

        try:
            # We call the imported service function here
            post = get_post_by_id(post_id)

            if not post:
                return jsonify({"error": "Post not found"}), 404

            if post.hidden:
                return jsonify({"error": "Post is hidden"}), 403

            return jsonify({
                "post": {
                    "id": post.id,
                    "content": post.content,
                    "latitude": post.latitude,
                    "longitude": post.longitude,
                    "score": post.score,
                    "flag_count": post.flag_count,
                    "reply_count": post.reply_count,
                    "created_at": post.created_at.isoformat(),
                    "updated_at": post.updated_at.isoformat()
                }
            }), 200

        except Exception as e:
            return jsonify({"error": f"Failed to fetch post: {str(e)}"}), 500

    # ========================================================================
    # REPLY ENDPOINTS (Sprint 3 - US-3.4, US-3.5)
    # ========================================================================

    @app.route('/api/reply/<post_id>', methods=['POST'])
    def create_new_reply(post_id):
        """
        Create a reply to a post
        Authentication: Bearer device_id
        Body: {
            "content": "Reply content"
        }
        Returns: 201 with reply data
        """
        auth = request.headers.get('Authorization')
        if not authenticate(auth): # This checks verification
            return jsonify({"error": "Unauthorized or device not verified"}), 401

        device_id = auth.split(' ')[1]
        data = request.get_json()

        if not data or 'content' not in data:
            return jsonify({"error": "Missing content"}), 400

        content = data['content'].strip()

        # Validate content length
        if len(content) == 0 or len(content) > 200:
            return jsonify({"error": "Content must be 1-200 characters"}), 400

        try:
            reply = create_reply(post_id, device_id, content)

            if not reply:
                return jsonify({"error": "Post not found"}), 404

            return jsonify({
                "message": "Reply created successfully",
                "reply": {
                    "id": reply.id,
                    "post_id": reply.post_id,
                    "content": reply.content,
                    "created_at": reply.created_at.isoformat()
                }
            }), 201
        except RateLimitExceeded as rle:
            response = jsonify({"error": rle.message})
            response.headers['Retry-After'] = str(rle.retry_after)
            return response, 429
        except Exception as e:
            return jsonify({"error": f"Failed to create reply: {str(e)}"}), 500

    # --- ADDED ROUTE ---
    @app.route('/api/replies/<post_id>', methods=['GET'])
    def get_replies(post_id):
        """
        Get all replies for a post
        Authentication: Bearer device_id
        Returns: 200 with list of replies
        """
        auth = request.headers.get('Authorization')
        if not authenticate(auth):
            return jsonify({"error": "Unauthorized"}), 401

        try:
            # We call the imported service function here
            replies = get_replies_for_post(post_id)

            replies_data = []
            for reply in replies:
                replies_data.append({
                    "id": reply.id,
                    "post_id": reply.post_id,
                    "content": reply.content,
                    "created_at": reply.created_at.isoformat()
                })

            return jsonify({
                "replies": replies_data,
                "count": len(replies_data)
            }), 200

        except Exception as e:
            return jsonify({"error": f"Failed to fetch replies: {str(e)}"}), 500

    # ========================================================================
    # VOTE ENDPOINTS (Sprint 3 - US-3.1, US-3.2)
    # ========================================================================

    @app.route('/api/vote/<post_id>', methods=['POST'])
    def vote_on_post(post_id):
        """
        Vote on a post
        Authentication: Bearer device_id
        Body: {
            "vote_type": true/false/null  (true = upvote, false = downvote, null = remove vote)
        }
        Returns: 201 with updated score
        """
        auth = request.headers.get('Authorization')
        if not authenticate(auth): # This checks verification
            return jsonify({"error": "Unauthorized or device not verified"}), 401

        device_id = auth.split(' ')[1]
        data = request.get_json()

        if 'vote_type' not in data:
            return jsonify({"error": "Missing vote_type"}), 400

        anon_id = device_id
        vote_type = data['vote_type']

        # Accept boolean (true/false) or null (remove vote)
        if vote_type is not None and not isinstance(vote_type, bool):
            return jsonify({"error": "vote_type must be true, false, or null"}), 400

        try:
            score = create_or_update_vote(post_id, anon_id, vote_type)

            if score is None:
                return jsonify({"error": "Post not found"}), 404

            post = get_post_by_id(post_id)

            if score <= -5:
                post.hidden = 1

            # Determine vote action message
            if vote_type is None:
                vote_action = "removed"
            else:
                vote_action = "upvote" if vote_type else "downvote"

            return jsonify({
                "message": "Vote recorded" if vote_type is not None else "Vote removed",
                "post_id": post_id,
                "vote_type": vote_action,
                "new_score": score
            }), 201

        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({"error": f"Failed to vote: {str(e)}"}), 500

    # ========================================================================
    # FLAG ENDPOINTS (Sprint 4 - US-4.1, US-4.2)
    # ========================================================================

    @app.route('/api/flag/<post_id>', methods=['POST'])
    def flag_post(post_id):
        """
        Flag a post for moderation
        Authentication: Bearer device_id
        Body: {
            "reason": "spam|indecency|illegal|other"
        }
        Returns: 201 with flag data
        """
        auth = request.headers.get('Authorization')
        if not authenticate(auth): # This checks verification
            return jsonify({"error": "Unauthorized or device not verified"}), 401

        device_id = auth.split(' ')[1]
        data = request.get_json()

        if 'reason' not in data:
            return jsonify({"error": "Missing reason"}), 400

        anon_id = device_id
        reason = data['reason']

        valid_reasons = ['spam', 'indecency', 'illegal', 'other']
        if reason not in valid_reasons:
            return jsonify({"error": f"Invalid reason. Use: {', '.join(valid_reasons)}"}), 400

        try:
            success = create_flag(post_id, anon_id, reason)

            if not success:
                return jsonify({"error": "Post not found or already flagged by this device"}), 409

            return jsonify({
                "message": "Post flagged successfully",
                "post_id": post_id,
                "reason": reason
            }), 201

        except Exception as e:
            return jsonify({"error": f"Failed to flag post: {str(e)}"}), 500
