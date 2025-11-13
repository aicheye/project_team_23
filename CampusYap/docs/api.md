# CampusYap API Documentation

**Version:** 1.0.0  
**Base URL (Development):** `http://localhost:5000`  
**Base URL (Production):** `https://campusyap.com`

---

## Table of Contents
1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Error Handling](#error-handling)
4. [Health Check Endpoints](#health-check-endpoints)
5. [Verification Endpoints](#verification-endpoints)
6. [Post Endpoints](#post-endpoints)
7. [Reply Endpoints](#reply-endpoints)
8. [Vote Endpoints](#vote-endpoints)
9. [Flag Endpoints](#flag-endpoints)

---

## Overview

CampusYap is a location-based anonymous social platform for university campuses. This API handles user verification, post creation, replies, voting, and content moderation.

### Key Features
- Email verification for @uwaterloo.ca and @mylaurier.ca domains
- Anonymous posting with device-based authentication
- Location-based post discovery
- Upvote/downvote system
- Reply threads
- Content flagging and moderation

---

## Authentication

All endpoints (except health checks and verification endpoints) require verification through a registered device.  
The authentication flow is:

1. **Device Registration**: Send email + device_id to `/api/verify`
2. **Email Confirmation**: User clicks verification link with token
3. **Verified Access**: Use device_id in requests to access protected endpoints

### Required Fields
- `anon_id`: UUID string for anonymous posting (can vary per post, not hashed)

**Note:** Both IDs should be sent as plain UUID strings. The backend handles any necessary hashing internally.

---

## Error Handling

### Standard Error Response Format
```json
{
  "error": "Error message description"
}
```

### Common HTTP Status Codes
- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid input data
- `403 Forbidden` - Device not verified or unauthorized
- `404 Not Found` - Resource not found
- `409 Conflict` - Duplicate or conflicting request
- `500 Internal Server Error` - Server error

---

## Health Check Endpoints

### 1. Root Health Check
**GET** `/`

Simple health check to verify the service is running.

#### Response
```json
{
  "service": "CampusYap API",
  "status": "running",
  "version": "1.0.0",
  "timestamp": "2025-11-13T12:00:00.000000+00:00"
}
```

**Status Code:** `200 OK`

---

### 2. Detailed Health Check
**GET** `/api/health`

Detailed health check including database connectivity status.

#### Response
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2025-11-13T12:00:00.000000+00:00"
}
```

**Status Code:** `200 OK`

---

## Verification Endpoints

### 3. Request Email Verification
**POST** `/api/verify`

Request a verification token for a university email address.

#### Request Body
```json
{
  "email": "user@uwaterloo.ca",
  "device_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### Fields
- `email` (string, required): University email (@uwaterloo.ca or @mylaurier.ca)
- `device_id` (string, required): Unique UUID identifier for the device (plain UUID string)

#### Success Response
```json
{
  "message": "Verification token generated",
  "email": "user@uwaterloo.ca",
  "token": "abc123xyz789",
  "expires_at": "2025-11-13T13:00:00.000000+00:00"
}
```

**Status Code:** `200 OK`

#### Error Responses
- `400` - Missing email or device_id
- `400` - Invalid email domain (must be uwaterloo.ca or mylaurier.ca)
- `500` - Server error creating verification

**Note:** The `token` field in the response is for testing only and will be removed in production. Users will receive the token via email.

---

### 4. Confirm Email Verification
**GET** `/api/confirm/<token>?email=user@uwaterloo.ca`

Confirm email verification using the token sent via email.

#### URL Parameters
- `token` (string, required): Verification token from email

#### Query Parameters
- `email` (string, required): Email address being verified

#### Example
```
GET /api/confirm/123456?email=user@uwaterloo.ca
```

#### Success Response
```json
{
  "message": "Email verified successfully",
  "email": "user@uwaterloo.ca",
  "verified": true
}
```

**Status Code:** `200 OK`

#### Error Responses
```json
{
  "error": "Invalid or expired token",
  "verified": false
}
```

**Status Code:** `403 Forbidden`

- `400` - Missing email parameter
- `403` - Invalid or expired token
- `500` - Verification failed

---

### 5. Check Verification Status
**GET** `/api/verify/<device_id>`

Check if a device's email is verified.

#### URL Parameters
- `device_id` (string, required): Device identifier to check

#### Example
```
GET /api/verify/550e8400-e29b-41d4-a716-446655440000
```

#### Response
```json
{
  "device_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@uwaterloo.ca",
  "verified": true
}
```

**Status Code:** `200 OK`

#### Error Responses
- `500` - Failed to check verification status

---

## Post Endpoints

### 6. Create Post
**POST** `/api/post`

Create a new anonymous post at the user's location.

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Request Body
```json
{
  "anon_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "content": "This is my post content!",
  "latitude": 43.4723,
  "longitude": -80.5449
}
```

#### Fields
- `device_id` (string, required): Verified device UUID identifier (from Authorization header)
- `anon_id` (string, required): Anonymous UUID identifier for this post
- `content` (string, required): Post text (1-200 characters)
- `latitude` (float, required): Post location latitude (-90 to 90)
- `longitude` (float, required): Post location longitude (-180 to 180)

#### Success Response
```json
{
  "message": "Post created successfully",
  "post": {
    "id": "00000000-0000-0000-0000-000000000000",
    "content": "This is my post content!",
    "latitude": 43.4723,
    "longitude": -80.5449,
    "score": 0,
    "created_at": "2025-11-13T12:00:00.000000",
    "reply_count": 0
  }
}
```

**Status Code:** `201 Created`

#### Error Responses
- `400` - Missing required field (device_id, anon_id, content, latitude, longitude)
- `400` - Content must be 1-200 characters
- `400` - Invalid coordinates
- `403` - Device email not verified
- `500` - Failed to create post

---

### 7. Get Posts Feed
**GET** `/api/posts?lat=<latitude>&lon=<longitude>&sort=<sort_method>&limit=<limit>&offset=<offset>`

Retrieve posts near a specific location.

#### Query Parameters
- `lat` (float, required): User's current latitude
- `lon` (float, required): User's current longitude
- `sort` (string, optional): Sort method - `hot`, `new`, or `top` (default: `hot`)
- `limit` (integer, optional): Number of posts to return (1-100, default: 20)
- `offset` (integer, optional): Pagination offset (default: 0)

#### Sort Methods
- `hot` - Trending posts (score weighted by time)
- `new` - Newest posts first
- `top` - Highest scored posts

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Fields
- `device_id` (string, required): Verified device UUID identifier (from Authorization header)

#### Example
```
GET /api/posts?&lat=43.4723&lon=-80.5449&sort=hot&limit=20&offset=0
```

#### Success Response
```json
{
  "posts": [
    {
      "id": "00000000-0000-0000-0000-000000000000",
      "content": "This is a post!",
      "latitude": 43.4723,
      "longitude": -80.5449,
      "score": 15,
      "reply_count": 3,
      "created_at": "2025-11-13T12:00:00.000000",
      "rank_score": 42.5
    },
    {
      "id": "00000000-0000-0000-0000-000000000001",
      "content": "Another post nearby",
      "latitude": 43.4725,
      "longitude": -80.5450,
      "score": 8,
      "reply_count": 1,
      "created_at": "2025-11-13T11:30:00.000000",
      "rank_score": 38.2
    }
  ],
  "count": 2,
  "sort": "hot",
  "limit": 20,
  "offset": 0
}
```

**Status Code:** `200 OK`

#### Error Responses
- `400` - Missing device parameter
- `400` - Missing or invalid lat/lon parameters
- `400` - Invalid sort option
- `400` - Limit must be between 1 and 100
- `403` - Device email not verified
- `500` - Failed to fetch posts

**Note:** Default radius is 10km from user's location.

---

### 8. Get Single Post
**GET** `/api/post/<post_id>`

Retrieve details for a specific post.

#### URL Parameters
- `post_id` (integer, required): Post identifier

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Fields
- `device_id`: Verified device UUID identifier (from Authorization header)

#### Example
```
GET /api/post/00000000-0000-0000-0000-000000000000
```

#### Success Response
```json
{
  "post": {
    "id": "00000000-0000-0000-0000-000000000000",
    "content": "This is my post content!",
    "latitude": 43.4723,
    "longitude": -80.5449,
    "score": 15,
    "flag_count": 0,
    "reply_count": 3,
    "created_at": "2025-11-13T12:00:00.000000",
    "updated_at": "2025-11-13T12:00:00.000000"
  }
}
```

**Status Code:** `200 OK`

#### Error Responses
- `403` - Post is hidden (flagged and removed)
- `404` - Post not found
- `500` - Failed to fetch post

---

## Reply Endpoints

### 9. Create Reply
**POST** `/api/reply/<post_id>`

Create a reply to an existing post.

#### URL Parameters
- `post_id` (integer, required): Post to reply to

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Request Body
```json
{
  "anon_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "content": "This is my reply!"
}
```

#### Fields
- `device_id` (string, required): Verified device UUID identifier (from Authorization header)
- `anon_id` (string, required): Anonymous UUID identifier for this reply
- `content` (string, required): Reply text (1-200 characters)

#### Success Response
```json
{
  "message": "Reply created successfully",
  "reply": {
    "id": 456,
    "post_id": 123,
    "content": "This is my reply!",
    "created_at": "2025-11-13T12:30:00.000000"
  }
}
```

**Status Code:** `201 Created`

#### Error Responses
- `400` - Missing device_id, anon_id, or content
- `400` - Content must be 1-200 characters
- `403` - Device email not verified
- `404` - Post not found
- `500` - Failed to create reply

---

### 10. Get Replies
**GET** `/api/replies/<post_id>`

Retrieve all replies for a specific post.

#### URL Parameters
- `post_id` (integer, required): Post identifier

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Fields
- `device_id` (string, required): Verified device UUID identifier (from Authorization header)

#### Example
```
GET /api/replies/00000000-0000-0000-0000-000000000000
```

#### Success Response
```json
{
  "replies": [
    {
      "id": "00000000-0000-0000-0000-000000000000",
      "post_id": 123,
      "content": "First reply!",
      "created_at": "2025-11-13T12:30:00.000000"
    },
    {
      "id": "00000000-0000-0000-0000-000000000001",
      "post_id": 123,
      "content": "Second reply!",
      "created_at": "2025-11-13T12:35:00.000000"
    }
  ],
  "count": 2
}
```

**Status Code:** `200 OK`

#### Error Responses
- `500` - Failed to fetch replies

---

## Vote Endpoints

### 11. Vote on Post
**POST** `/api/vote/<post_id>`

Upvote or downvote a post. Updates existing vote if user has already voted.

#### URL Parameters
- `post_id` (integer, required): Post to vote on

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Request Body
```json
{
  "anon_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "vote_type": true
}
```

#### Fields
- `device_id` (string, required): Verified device UUID identifier (from Authorization header)
- `anon_id` (string, required): Anonymous UUID identifier
- `vote_type` (boolean, required): `true` for upvote, `false` for downvote

#### Success Response
```json
{
  "message": "Vote recorded",
  "post_id": "00000000-0000-0000-0000-000000000000",
  "vote_type": "upvote",
  "new_score": 16
}
```

**Status Code:** `201 Created`

#### Error Responses
- `400` - Missing device_id, anon_id, or vote_type
- `400` - vote_type must be true or false (boolean)
- `403` - Device email not verified
- `404` - Post not found
- `500` - Failed to vote

**Note:** Users can change their vote by submitting a new vote_type. The post score is automatically recalculated.

---

## Flag Endpoints

### 12. Flag Post
**POST** `/api/flag/<post_id>`

Report a post for violating community guidelines.

#### URL Parameters
- `post_id` (integer, required): Post to flag

#### Request Headers
- `Authorization: Bearer <device_id>`

#### Request Body
```json
{
  "anon_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "reason": "spam"
}
```

#### Fields
- `device_id` (string, required): Verified device UUID identifier (from Authorization header)
- `anon_id` (string, required): Anonymous UUID identifier
- `reason` (string, required): Flag reason - `spam`, `indecency`, `illegal`, or `other`

#### Flag Reasons
- `spam` - Unsolicited advertising or repetitive content
- `indecency` - Inappropriate or offensive content
- `illegal` - Content promoting illegal activities
- `other` - Other violations

#### Success Response
```json
{
  "message": "Post flagged successfully",
  "post_id": 123,
  "reason": "spam"
}
```

**Status Code:** `201 Created`

#### Error Responses
- `400` - Missing anon_id or reason
- `400` - Invalid reason (must be spam, indecency, illegal, or other)
- `403` - Device email not verified
- `409` - Post not found or already flagged by this user
- `500` - Failed to flag post

**Note:** Posts with multiple flags may be automatically hidden pending review.

---

## Data Models

### Post Object
```json
{
  "id": 123,
  "content": "Post text",
  "latitude": 43.4723,
  "longitude": -80.5449,
  "score": 15,
  "flag_count": 0,
  "reply_count": 3,
  "created_at": "2025-11-13T12:00:00.000000",
  "updated_at": "2025-11-13T12:00:00.000000",
  "rank_score": 42.5
}
```

### Reply Object
```json
{
  "id": 456,
  "post_id": 123,
  "content": "Reply text",
  "created_at": "2025-11-13T12:30:00.000000"
}
```

---

## Rate Limiting

*To be implemented in future versions*

---

## Notes

- All timestamps are in ISO 8601 format (UTC)
- Geographic coordinates use WGS84 datum
- Content is limited to 200 characters per post/reply
- Device IDs and Anonymous IDs should be UUID strings generated client-side
- Device IDs must remain consistent for verification to work
- Email verification tokens expire after a set period (check `expires_at` field)
