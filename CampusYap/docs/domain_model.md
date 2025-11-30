# CampusYap Domain Model

## Overview
This document describes the domain entities, attributes, relationships, and business rules for the CampusYap system. The model supports anonymous posting, location-based filtering, voting, and moderation.

---

## Domain Entities

### 1. Verification
Represents email verification records for campus users.

**Attributes:**
- `device` (TEXT, PRIMARY KEY) — Unique device identifier (UUID)
- `email` (TEXT) — Campus email address (uwaterloo.ca or mylaurier.ca)
- `token` (TEXT) — 6-digit verification code (hashed)
- `verified` (BOOLEAN) — Verification status (default: false)
- `created_at` (TIMESTAMP) — Token generation timestamp
- `expires_at` (TIMESTAMP) — Token expiry (created_at + 15 minutes)

**Business Rules:**
- Email must match domain whitelist: `uwaterloo.ca`, `mylaurier.ca`
- Token expires after 15 minutes
- One active token per email
- Verified status persists indefinitely
- Tokens are hashed (SHA-256) before storage

**Relationships:**
- No direct foreign keys (verification state is checked, not linked to posts)

---

### 2. Post
Represents an anonymous message posted by a verified user.

**Attributes:**
- `id` (INTEGER, PRIMARY KEY, AUTO_INCREMENT) — Unique post identifier
- `anon_id` (TEXT, NOT NULL) — Hashed anonymous user identifier (UUID)
- `content` (TEXT, NOT NULL) — Post text (max 200 characters)
- `latitude` (REAL) — Post location latitude (rounded to 2 decimals)
- `longitude` (REAL) — Post location longitude (rounded to 2 decimals)
- `score` (INTEGER, DEFAULT 0) — Net vote score (upvotes - downvotes)
- `flag_count` (INTEGER, DEFAULT 0) — Number of user reports
- `hidden` (BOOLEAN, DEFAULT 0) — Visibility flag (1 = hidden from feed)
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP) — Creation timestamp
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP) — Last modification timestamp

**Computed Attributes:**
- `rank_score` = `score - (0.1 * hours_since_created)` — Used for "Hot" sorting
- `reply_count` — Count of associated Reply entities

**Business Rules:**
- Content length: 1-200 characters
- Location must be within 10 km of known campus coordinates
- Posts with `score ≤ -5` are auto-hidden
- Posts with `flag_count ≥ 3` are auto-hidden
- Hidden posts remain in database but excluded from feed queries
- `anon_id` is hashed before storage and never linked to email

**Relationships:**
- **1 Post → 0..N Replies** (one-to-many)
  - A post can have zero or multiple replies
  - Cascade delete: deleting a post removes all replies
- **1 Post → 0..N Votes** (one-to-many)
  - A post can have zero or multiple votes
  - Votes influence score

---

### 3. Reply
Represents an anonymous response to a Post.

**Attributes:**
- `id` (INTEGER, PRIMARY KEY, AUTO_INCREMENT) — Unique reply identifier
- `post_id` (INTEGER, FOREIGN KEY → Post.id, NOT NULL) — Parent post reference
- `anon_id` (TEXT, NOT NULL) — Hashed anonymous user identifier (UUID)
- `content` (TEXT, NOT NULL) — Reply text (max 200 characters)
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP) — Creation timestamp

**Business Rules:**
- Content length: 1-200 characters
- Replies do not have scores or voting
- Replies use separate anonymous IDs (not linked to post author)
- Replies cannot be nested (no replies to replies in MVP)

**Relationships:**
- **N Replies → 1 Post** (many-to-one)
  - Each reply belongs to exactly one post
  - Foreign key: `post_id` REFERENCES `posts(id)` ON DELETE CASCADE

---

### 4. Vote
Represents a user's upvote or downvote on a Post.

**Attributes:**
- `id` (INTEGER, PRIMARY KEY, AUTO_INCREMENT) — Unique vote identifier
- `post_id` (INTEGER, FOREIGN KEY → Post.id, NOT NULL) — Target post
- `anon_id` (TEXT, NOT NULL) — Hashed anonymous user identifier (UUID)
- `vote_type` (TEXT, NOT NULL) — "up" or "down"
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP) — Vote timestamp

**Constraints:**
- UNIQUE constraint on (`post_id`, `anon_id`) — one vote per user per post

**Business Rules:**
- Users can upvote OR downvote, not both simultaneously
- Users can change their vote (updates `vote_type` and adjusts `post.score`)
- Upvote: increments `post.score` by +1
- Downvote: decrements `post.score` by -1
- Changing vote adjusts score by ±2 (removes old vote, applies new)

**Relationships:**
- **N Votes → 1 Post** (many-to-one)
  - Each vote belongs to exactly one post
  - Foreign key: `post_id` REFERENCES `posts(id)` ON DELETE CASCADE

---

### 5. Flag (Moderation Report)
Represents a user report for inappropriate content.

**Attributes:**
- `id` (INTEGER, PRIMARY KEY, AUTO_INCREMENT) — Unique flag identifier
- `post_id` (INTEGER, FOREIGN KEY → Post.id, NOT NULL) — Flagged post
- `anon_id` (TEXT, NOT NULL) — Reporter's hashed UUID
- `reason` (TEXT) — Flag reason ("spam", "harassment", "inappropriate", "other")
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP) — Report timestamp

**Constraints:**
- UNIQUE constraint on (`post_id`, `anon_id`) — one flag per user per post

**Business Rules:**
- Each user can flag a post once
- 3 flags → auto-hide post
- Flags are reviewed by moderators (admin dashboard, future feature)
- False flags can result in reporter restrictions (future)

**Relationships:**
- **N Flags → 1 Post** (many-to-one)
  - Each flag targets exactly one post
  - Foreign key: `post_id` REFERENCES `posts(id)` ON DELETE CASCADE

---

### 6. Session (Android-only, not persisted in backend)
Represents a user's active session state in the Android app.

**Attributes (Android SharedPreferences):**
- `session_uuid` (TEXT) — Unique identifier for this app installation
- `verified_email` (TEXT) — Cached verified email (stored locally only)
- `last_location_lat` (REAL) — Last known latitude
- `last_location_lon` (REAL) — Last known longitude
- `feed_sort_preference` (TEXT) — "hot", "new", or "top"

**Business Rules:**
- Session UUID generated on first app launch or after verification
- UUID is hashed before sending to backend as `anon_id`
- Session persists until app data is cleared or user manually resets
- No session data stored in backend database

---

## Domain Relationships Diagram

```
┌─────────────────┐
│  Verification   │
│  (email)        │
└─────────────────┘
        │
        │ (no FK, state check only)
        ↓
┌─────────────────┐
│     Session     │  (Android local)
│  (session_uuid) │
└─────────────────┘
        │
        │ Creates (as anon_id, hashed)
        ↓
┌─────────────────────────────────────────────────┐
│                     Post                        │
│  id, anon_id, content, lat, lon, score,        │
│  flag_count, hidden, created_at, updated_at    │
└─────────────────────────────────────────────────┘
        │                    │                    │
        │ 1                  │ 1                  │ 1
        │                    │                    │
        ↓ N                  ↓ N                  ↓ N
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│    Reply    │     │    Vote     │     │    Flag     │
│  post_id    │     │  post_id    │     │  post_id    │
│  anon_id    │     │  anon_id    │     │  anon_id    │
│  content    │     │  vote_type  │     │  reason     │
└─────────────┘     └─────────────┘     └─────────────┘
```

**Cardinalities:**
- 1 Post → 0..* Replies (one-to-many)
- 1 Post → 0..* Votes (one-to-many)
- 1 Post → 0..* Flags (one-to-many)
- 1 Verification → 0..1 Session (one-to-optional-one, local only)

---

## Key Domain Rules

### Anonymity and Privacy
- **No linking between verified email and posts**
  - Backend never stores mapping of `email → anon_id`
  - Anonymous IDs are generated per session and hashed
- **Location privacy**
  - Coordinates rounded to 2 decimal places (~1 km accuracy)
  - Exact user location never stored
  - Only post locations stored

### Content Moderation
- **Auto-hide thresholds:**
  - `score ≤ -5` → `hidden = 1`
  - `flag_count ≥ 3` → `hidden = 1`
- **Hidden posts:**
  - Excluded from feed queries via `WHERE hidden = 0`
  - Remain in database for audit/review
  - Can be restored by admin (future feature)

### Geolocation Filtering
- **Campus boundaries:**
  - UWaterloo center: (43.4723, -80.5449)
  - Laurier center: (43.4747, -80.5255)
  - Radius: 10 km
- **Feed filtering:**
  - Backend calculates distance using Haversine formula
  - Only returns posts within user's 10 km radius
  - Users outside radius receive 403 Forbidden

### Ranking and Sorting
- **"Hot" ranking formula:**
  ```
  rank_score = score - (0.1 * hours_since_created)
  ```
  - Balances popularity (score) with recency
  - Posts decay by 0.1 per hour
- **Sort options:**
  - Hot: `ORDER BY rank_score DESC`
  - New: `ORDER BY created_at DESC`
  - Top: `ORDER BY score DESC, created_at DESC`

### Rate Limiting (Backend)
- **Posts:** Max 10 per anon_id per hour
- **Replies:** Max 20 per anon_id per hour
- **Votes:** One per post per anon_id (can change vote once)
- **Flags:** One per post per anon_id

---

## Entity Lifecycle States

### Post Lifecycle
```
[Created] → [Visible] → [Hidden by votes] → [Hidden by flags] → [Deleted by admin]
                ↓
           [Visible again] (if score improves or admin restores)
```

**State transitions:**
- Created: `score = 0, hidden = 0`
- Hidden by votes: `score ≤ -5` → `hidden = 1`
- Hidden by flags: `flag_count ≥ 3` → `hidden = 1`
- Deleted: Physical deletion (future admin feature)

### Verification Lifecycle
```
[Token generated] → [Token sent] → [Token validated] → [Email verified]
         ↓
    [Token expired] (15 min timeout)
```

**State transitions:**
- Generated: `verified = 0, token = <hashed>`
- Expired: `created_at + 15 min < NOW()`
- Verified: `verified = 1`

---

## Data Integrity Constraints

### Database Constraints
```sql
-- Post constraints
CHECK (length(content) > 0 AND length(content) <= 200)
CHECK (score >= -1000 AND score <= 1000) -- sanity bounds
CHECK (latitude >= -90 AND latitude <= 90)
CHECK (longitude >= -180 AND longitude <= 180)

-- Vote constraints
CHECK (vote_type IN ('up', 'down'))
UNIQUE (post_id, anon_id) -- one vote per user per post

-- Flag constraints
CHECK (reason IN ('spam', 'harassment', 'inappropriate', 'other'))
UNIQUE (post_id, anon_id) -- one flag per user per post

-- Verification constraints
CHECK (email LIKE '%@uwaterloo.ca' OR email LIKE '%@mylaurier.ca')
CHECK (length(token) = 6 OR token IS NULL)
```

### Foreign Key Constraints
```sql
-- Cascade delete: removing post removes replies, votes, flags
ALTER TABLE replies ADD CONSTRAINT fk_reply_post 
  FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE;

ALTER TABLE votes ADD CONSTRAINT fk_vote_post 
  FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE;

ALTER TABLE flags ADD CONSTRAINT fk_flag_post 
  FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE;
```

---

## Domain Glossary

| Term | Definition |
|------|------------|
| **anon_id** | Hashed UUID representing a user session; not linked to email |
| **Campus geofence** | 10 km radius around UWaterloo or Laurier coordinates |
| **Feed** | List of posts visible to user based on location and filters |
| **Hidden post** | Post with `hidden = 1`; excluded from feed but kept in DB |
| **Rank score** | Computed score used for "Hot" sorting; decays over time |
| **Session UUID** | Unique identifier for Android app installation; locally stored |
| **Token** | 6-digit verification code sent via email; expires in 15 min |
| **Verified user** | User who has confirmed campus email via token |
| **Yap** | Informal term for a post (short anonymous message) |

---

## Summary

The CampusYap domain model is designed around:
- **Anonymity:** No persistent links between emails and posts
- **Location-awareness:** All content scoped to 10 km campus radius
- **Community moderation:** Vote-based and flag-based hiding
- **Simplicity:** Minimal entities to support MVP features in 4 sprints

This model supports all use cases defined in `use_cases.md` and provides a foundation for future enhancements (e.g., direct messaging, trending topics, admin dashboard).
