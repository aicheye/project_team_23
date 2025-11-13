# CampusYap API Documentation

Base URL: `http://localhost:5000` (dev) or `https://your-server.com` (prod)

## Authentication
All endpoints require `anon_id` (hashed device UUID) in request body.

## Endpoints

### 1. Request Verification
**POST** `/api/verify`
```json
{
  "email": "user@uwaterloo.ca",
  "device_id": "hashed_device_uuid"
}
```
Response: `200 OK`

### 2. Confirm Verification
**GET** `/api/confirm/<token>?email=user@uwaterloo.ca`

Response: `200 OK` or `403 Forbidden`

### 3. Create Post
**POST** `/api/post`
```json
{
  "anon_id": "hashed_uuid",
  "content": "Post text (1-200 chars)",
  "latitude": 43.4723,
  "longitude": -80.5449
}
```
Response: `201 Created`

### 4. Get Feed
**GET** `/api/posts?lat=43.47&lon=-80.54&sort=hot&limit=20&offset=0`

Response: Array of posts

### 5. Vote on Post
**POST** `/api/vote/<post_id>`
```json
{
  "anon_id": "hashed_uuid",
  "vote_type": true  // true = upvote, false = downvote
}
```
