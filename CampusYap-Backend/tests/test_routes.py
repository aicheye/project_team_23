import json

from src.models import Post, Verification


def test_health_check(test_client):
    """Test the health check endpoint"""
    response = test_client.get('/api/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert data['database'] == 'connected'

def test_verification_flow(test_client, init_database):
    """Test the full verification flow"""
    email = "test@uwaterloo.ca"
    device_id = "test_device_123"

    # 1. Request Verification
    response = test_client.post('/api/verify', json={
        "email": email,
        "device_id": device_id
    })
    assert response.status_code == 200
    
    # Get the token from DB (since we mocked email)
    # We need to hash the device_id to find the record
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    verification = Verification.query.get(device_id_hash)
    assert verification is not None
    
    # We can't easily get the plaintext token because it's hashed in DB.
    # However, for testing purposes, we can manually set a known token hash or 
    # we can mock the random generation. 
    # A better approach for integration testing without mocking internals too much 
    # is to rely on the fact that we can't get the token unless we intercept the email.
    # But here we want to test the *endpoints*.
    
    # Let's cheat slightly and update the record with a known hash for a known token
    known_token = "123456"
    known_token_hash = hashlib.sha256(known_token.encode()).hexdigest()
    verification.token = known_token_hash
    init_database.session.commit()

    # 2. Confirm Verification
    response = test_client.get(f'/api/confirm/{known_token}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['verified'] is True
    assert data['email'] == email

    # 3. Check Verification Status
    response = test_client.get(f'/api/verify/{device_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['verified'] is True
    assert data['email'] == email

def test_create_post_unverified(test_client):
    """Test creating a post without verification"""
    response = test_client.post('/api/post', headers={
        'Authorization': 'Bearer unverified_device'
    }, json={
        "content": "Hello World",
        "latitude": 43.4723,
        "longitude": -80.5449
    })
    assert response.status_code == 401

def test_create_post_success(test_client, init_database):
    """Test creating a post successfully"""
    # Setup verified user
    device_id = "verified_device"
    email = "user@uwaterloo.ca"
    
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    verification = Verification(
        device_id=device_id_hash,
        email=email,
        verified=True,
        expires_at=None # Should handle nullable or future date
    )
    # Fix expires_at
    from datetime import datetime, timedelta, timezone
    verification.expires_at = datetime.now(timezone.utc) + timedelta(days=1)
    
    init_database.session.add(verification)
    init_database.session.commit()

    # Create Post
    response = test_client.post('/api/post', headers={
        'Authorization': f'Bearer {device_id}'
    }, json={
        "content": "Hello Waterloo!",
        "latitude": 43.4723,
        "longitude": -80.5449
    })
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['post']['content'] == "Hello Waterloo!"
    assert 'id' in data['post']

def test_get_posts_location(test_client, init_database):
    """Test fetching posts by location"""
    # Setup verified user
    device_id = "verified_device"
    email = "user@uwaterloo.ca"
    
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    from datetime import datetime, timedelta, timezone
    verification = Verification(
        device_id=device_id_hash,
        email=email,
        verified=True,
        expires_at=datetime.now(timezone.utc) + timedelta(days=1)
    )
    init_database.session.add(verification)
    
    # Add some posts
    # Post 1: Waterloo
    post1 = Post(
        anon_id=device_id_hash,
        content="Waterloo Post",
        latitude=43.4723,
        longitude=-80.5449
    )
    # Post 2: Far away (Toronto)
    post2 = Post(
        anon_id=device_id_hash,
        content="Toronto Post",
        latitude=43.6532,
        longitude=-79.3832
    )
    init_database.session.add(post1)
    init_database.session.add(post2)
    init_database.session.commit()

    # Get posts near Waterloo
    response = test_client.get('/api/posts?lat=43.4723&lon=-80.5449', headers={
        'Authorization': f'Bearer {device_id}'
    })
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['posts']) == 1
    assert data['posts'][0]['content'] == "Waterloo Post"

def test_reply_flow(test_client, init_database):
    """Test replying to a post"""
    # Setup verified user
    device_id = "verified_device"
    email = "user@uwaterloo.ca"
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    from datetime import datetime, timedelta, timezone
    verification = Verification(
        device_id=device_id_hash,
        email=email,
        verified=True,
        expires_at=datetime.now(timezone.utc) + timedelta(days=1)
    )
    init_database.session.add(verification)
    
    # Create Post
    post = Post(
        anon_id=device_id_hash,
        content="Original Post",
        latitude=43.4723,
        longitude=-80.5449
    )
    init_database.session.add(post)
    init_database.session.commit()
    post_id = str(post.id)

    # Create Reply
    response = test_client.post(f'/api/reply/{post_id}', headers={
        'Authorization': f'Bearer {device_id}'
    }, json={
        "content": "This is a reply"
    })
    assert response.status_code == 201
    
    # Get Replies
    response = test_client.get(f'/api/replies/{post_id}', headers={
        'Authorization': f'Bearer {device_id}'
    })
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['replies']) == 1
    assert data['replies'][0]['content'] == "This is a reply"

def test_vote_flow(test_client, init_database):
    """Test voting on a post"""
    # Setup verified user
    device_id = "verified_device"
    email = "user@uwaterloo.ca"
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    from datetime import datetime, timedelta, timezone
    verification = Verification(
        device_id=device_id_hash,
        email=email,
        verified=True,
        expires_at=datetime.now(timezone.utc) + timedelta(days=1)
    )
    init_database.session.add(verification)
    
    # Create Post
    post = Post(
        anon_id=device_id_hash,
        content="Vote me",
        latitude=43.4723,
        longitude=-80.5449,
        score=0
    )
    init_database.session.add(post)
    init_database.session.commit()
    post_id = str(post.id)

    # Upvote
    response = test_client.post(f'/api/vote/{post_id}', headers={
        'Authorization': f'Bearer {device_id}'
    }, json={
        "vote_type": True
    })
    if response.status_code != 201:
        print(f"Vote failed: {response.data}")
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['new_score'] == 1

    # Downvote (change vote) -> score should go from 1 to -1 (change is -2)
    response = test_client.post(f'/api/vote/{post_id}', headers={
        'Authorization': f'Bearer {device_id}'
    }, json={
        "vote_type": False
    })
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['new_score'] == -1

def test_flag_post(test_client, init_database):
    """Test flagging a post"""
    # Setup verified user
    device_id = "verified_device"
    email = "user@uwaterloo.ca"
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    from datetime import datetime, timedelta, timezone
    verification = Verification(
        device_id=device_id_hash,
        email=email,
        verified=True,
        expires_at=datetime.now(timezone.utc) + timedelta(days=1)
    )
    init_database.session.add(verification)
    
    # Create Post
    post = Post(
        anon_id=device_id_hash,
        content="Bad Post",
        latitude=43.4723,
        longitude=-80.5449
    )
    init_database.session.add(post)
    init_database.session.commit()
    post_id = str(post.id)

    # Flag
    response = test_client.post(f'/api/flag/{post_id}', headers={
        'Authorization': f'Bearer {device_id}'
    }, json={
        "reason": "spam"
    })
    assert response.status_code == 201
    
    # Check flag count
    updated_post = Post.query.get(post.id)
    assert updated_post.flag_count == 1


def test_request_verification_invalid_email(test_client):
    """Invalid email format should return 400"""
    response = test_client.post('/api/verify', json={
        "email": "not-an-email",
        "device_id": "dev1"
    })
    assert response.status_code == 400


def test_request_verification_invalid_domain(test_client):
    """Email with disallowed domain should return 403"""
    response = test_client.post('/api/verify', json={
        "email": "user@gmail.com",
        "device_id": "dev2"
    })
    assert response.status_code == 403


def test_confirm_invalid_token_format(test_client):
    """Non-6-digit token formats are rejected"""
    response = test_client.get('/api/confirm/abc')
    assert response.status_code == 400


def test_check_email_not_verified(test_client, init_database):
    """Checking a device that does not exist returns verified False"""
    response = test_client.get('/api/verify/nonexistent_device')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['verified'] is False


def test_get_posts_outside_boundary_and_missing_params(test_client, init_database):
    """Missing params => 400; outside campus => 403"""
    # Setup verified user
    device_id = "far_device"
    import hashlib
    device_id_hash = hashlib.sha256(device_id.encode()).hexdigest()
    from datetime import datetime, timedelta, timezone
    verification = Verification(
        device_id=device_id_hash,
        email="u@uwaterloo.ca",
        verified=True,
        expires_at=datetime.now(timezone.utc) + timedelta(days=1)
    )
    init_database.session.add(verification)
    init_database.session.commit()

    # Missing params
    response = test_client.get('/api/posts', headers={'Authorization': f'Bearer {device_id}'})
    assert response.status_code == 400

    # Outside boundary (lat/lon far away)
    response = test_client.get('/api/posts?lat=0&lon=0', headers={'Authorization': f'Bearer {device_id}'})
    assert response.status_code == 403
