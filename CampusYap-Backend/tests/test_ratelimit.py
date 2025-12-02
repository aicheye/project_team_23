"""
test_ratelimit.py

Unit tests for rate limiting functionality in CampusYap backend.
Tests POST /api/post and POST /api/reply/<post_id> endpoints.

Test Coverage:
- Within limit scenarios (9 posts → 10th succeeds, 19 replies → 20th succeeds)
- At limit scenarios (10 posts → 11th returns 429, 20 replies → 21st returns 429)
- Over limit scenarios (multiple attempts all return 429)
"""
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest, hashlib
from datetime import datetime, timezone, timedelta
from src.models import db, Post, Reply, Verification

# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def app():
    """Create Flask app for testing"""
    from src.app import create_app
    app = create_app()
    # Use test DB to isolate from development/CI DB
    app.config['TESTING'] = True
    app.config['PROPAGATE_EXCEPTIONS'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()
        yield app
        # Clean session and truncate all tables to isolate tests
        db.session.remove()
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()
        # Do not drop schema; keep table definitions untouched


@pytest.fixture
def client(app):
    """Flask test client"""
    return app.test_client()


@pytest.fixture
def verified_device_1(app):
    """Create first verified device"""
    device_id = "test-device-001"
    with app.app_context():
        device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
        verification = Verification(
            device_id=device_id_hash,
            email="user1@uwaterloo.ca",
            verified=True,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1)
        )
        db.session.add(verification)
        db.session.commit()
    return device_id


@pytest.fixture
def verified_device_2(app):
    """Create second verified device for multi-user tests"""
    device_id = "test-device-002"
    with app.app_context():
        device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
        verification = Verification(
            device_id=device_id_hash,
            email="user2@uwaterloo.ca",
            verified=True,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1)
        )
        db.session.add(verification)
        db.session.commit()
    return device_id


# ============================================================================
# POST RATE LIMIT TESTS
# ============================================================================

class TestPostRateLimits:
    """Test POST /api/post rate limiting (10 posts/hour)"""

    def test_within_limit_posts_succeed(self, client, verified_device_1):
        """Within limit: 9 posts succeed, 10th succeeds"""
        for i in range(10):
            response = client.post(
                '/api/post',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={
                    'content': f'Test post {i+1}',
                    'latitude': 43.4723,
                    'longitude': -80.5449
                }
            )
            assert response.status_code == 201
            data = response.get_json()
            assert 'post' in data
    
    def test_at_limit_eleventh_post_fails(self, client, verified_device_1):
        """At limit: 10 posts succeed, 11th returns 429"""
        # Create 10 posts (at limit)
        for i in range(10):
            response = client.post(
                '/api/post',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={
                    'content': f'Post {i+1}',
                    'latitude': 43.4723,
                    'longitude': -80.5449
                }
            )
            assert response.status_code == 201
        
        # 11th post should return 429
        response = client.post(
            '/api/post',
            headers={'Authorization': f'Bearer {verified_device_1}'},
            json={
                'content': 'Post 11 - should fail',
                'latitude': 43.4723,
                'longitude': -80.5449
            }
        )
        
        assert response.status_code == 429
        data = response.get_json()
        assert 'error' in data
        assert 'Rate limit exceeded' in data['error']
        assert 'Maximum 10 posts per hour' in data['error']
        assert response.headers.get('Retry-After') == '3600'
    
    def test_over_limit_multiple_429s(self, client, verified_device_1):
        """Over limit: All attempts beyond 10 return 429"""
        # Hit the limit
        for i in range(10):
            client.post(
                '/api/post',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={
                    'content': f'Post {i+1}',
                    'latitude': 43.4723,
                    'longitude': -80.5449
                }
            )
        
        # Try 3 more times - all should return 429
        for i in range(3):
            response = client.post(
                '/api/post',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={
                    'content': f'Over limit attempt {i+1}',
                    'latitude': 43.4723,
                    'longitude': -80.5449
                }
            )
            assert response.status_code == 429
            assert response.headers.get('Retry-After') == '3600'


# ============================================================================
# REPLY RATE LIMIT TESTS
# ============================================================================

class TestReplyRateLimits:
    """Test POST /api/reply/<post_id> rate limiting (20 replies/hour)"""

    def test_within_limit_replies_succeed(self, client, verified_device_1, verified_device_2):
        """Within limit: 19 replies succeed, 20th succeeds"""
        # Create a post to reply to (using device_2 so device_1 has full reply quota)
        post_response = client.post(
            '/api/post',
            headers={'Authorization': f'Bearer {verified_device_2}'},
            json={
                'content': 'Post for reply testing',
                'latitude': 43.4723,
                'longitude': -80.5449
            }
        )
        post_id = post_response.get_json()['post']['id']
        
        # Create 20 replies (at limit)
        for i in range(20):
            response = client.post(
                f'/api/reply/{post_id}',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={'content': f'Reply {i+1}'}
            )
            assert response.status_code == 201
            data = response.get_json()
            assert 'reply' in data
    
    def test_at_limit_21st_reply_fails(self, client, verified_device_1, verified_device_2):
        """At limit: 20 replies succeed, 21st returns 429"""
        # Create a post to reply to
        post_response = client.post(
            '/api/post',
            headers={'Authorization': f'Bearer {verified_device_2}'},
            json={
                'content': 'Post for reply testing',
                'latitude': 43.4723,
                'longitude': -80.5449
            }
        )
        post_id = post_response.get_json()['post']['id']
        
        # Create 20 replies
        for i in range(20):
            response = client.post(
                f'/api/reply/{post_id}',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={'content': f'Reply {i+1}'}
            )
            assert response.status_code == 201
        
        # 21st reply should return 429
        response = client.post(
            f'/api/reply/{post_id}',
            headers={'Authorization': f'Bearer {verified_device_1}'},
            json={'content': 'Reply 21 - should fail'}
        )
        
        assert response.status_code == 429
        data = response.get_json()
        assert 'error' in data
        assert 'Rate limit exceeded' in data['error']
        assert 'Maximum 20 replies per hour' in data['error']
        assert response.headers.get('Retry-After') == '3600'
    
    def test_over_limit_multiple_429s(self, client, verified_device_1, verified_device_2):
        """Over limit: All attempts beyond 20 return 429"""
        # Create a post to reply to
        post_response = client.post(
            '/api/post',
            headers={'Authorization': f'Bearer {verified_device_2}'},
            json={
                'content': 'Post for reply testing',
                'latitude': 43.4723,
                'longitude': -80.5449
            }
        )
        post_id = post_response.get_json()['post']['id']
        
        # Hit the limit
        for i in range(20):
            client.post(
                f'/api/reply/{post_id}',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={'content': f'Reply {i+1}'}
            )
        
        # Try 3 more times - all should return 429
        for i in range(3):
            response = client.post(
                f'/api/reply/{post_id}',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={'content': f'Over limit attempt {i+1}'}
            )
            assert response.status_code == 429
            assert response.headers.get('Retry-After') == '3600'


# ============================================================================
# RETRY-AFTER HEADER TESTS
# ============================================================================

class TestRetryAfterHeader:
    """Test that Retry-After header is properly set"""

    def test_post_429_has_retry_after(self, client, verified_device_1):
        """Post rate limit includes Retry-After: 3600"""
        # Hit limit
        for i in range(10):
            client.post(
                '/api/post',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={
                    'content': f'Post {i+1}',
                    'latitude': 43.4723,
                    'longitude': -80.5449
                }
            )
        
        # Trigger 429
        response = client.post(
            '/api/post',
            headers={'Authorization': f'Bearer {verified_device_1}'},
            json={
                'content': 'Rate limited',
                'latitude': 43.4723,
                'longitude': -80.5449
            }
        )
        
        assert response.status_code == 429
        assert 'Retry-After' in response.headers
        assert response.headers['Retry-After'] == '3600'
    
    def test_reply_429_has_retry_after(self, client, verified_device_1, verified_device_2):
        """Reply rate limit includes Retry-After: 3600"""
        # Create post
        post_response = client.post(
            '/api/post',
            headers={'Authorization': f'Bearer {verified_device_2}'},
            json={
                'content': 'Test post',
                'latitude': 43.4723,
                'longitude': -80.5449
            }
        )
        post_id = post_response.get_json()['post']['id']
        
        # Hit limit
        for i in range(20):
            client.post(
                f'/api/reply/{post_id}',
                headers={'Authorization': f'Bearer {verified_device_1}'},
                json={'content': f'Reply {i+1}'}
            )
        
        # Trigger 429
        response = client.post(
            f'/api/reply/{post_id}',
            headers={'Authorization': f'Bearer {verified_device_1}'},
            json={'content': 'Rate limited'}
        )
        
        assert response.status_code == 429
        assert 'Retry-After' in response.headers
        assert response.headers['Retry-After'] == '3600'