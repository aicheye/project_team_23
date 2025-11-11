# CampusYap Project Charter

## 1. Project Overview

**Project Name:** CampusYap (Android Anonymous Campus Feed)

**Purpose:**  
Develop a **mobile-first, location-aware anonymous discussion app** for University of Waterloo and Wilfrid Laurier students. The Android application will allow verified campus members to post, reply, and react anonymously to short, text-based messages (“yaps”) within a defined geographic radius. Only users in the same verified region can view or interact with posts.

**Scope:**  
Deliver a **functional Android prototype** that supports:
- Anonymous posting and replying within a campus geofence.
- Verification through school email (uwaterloo.ca or mylaurier.ca).
- Location-based feed filtering using Android location services.
- Upvote/downvote ranking system for posts.
- Basic moderation to reduce spam and abuse.

**Out of Scope:**  
- iOS version or cross-platform support.  
- Advanced AI moderation, sentiment analysis, or analytics.  
- Monetization, ad integration, or external campus feeds.

## 2. Objectives and Success Criteria

**Objectives**
- Build a responsive **Android app** with a simple and intuitive interface for viewing and creating anonymous posts.
- Implement **geolocation-based visibility**, limiting posts to nearby users (~10 km).
- Integrate **email domain verification** through token-based confirmation.
- Design a **secure backend** for authentication, post storage, and feed ranking.
- Include moderation features like **auto-hide** for posts below a threshold score.
- Maintain strong **privacy and anonymity**, ensuring minimal identifiable data storage.

**Success Criteria**
- Users can verify using school emails and access the app only after confirmation.
- Posts appear only for users located within a defined campus radius.
- Posts, replies, and votes persist correctly in the backend.
- Smooth performance with at least **100 concurrent simulated users**.
- End-to-end test coverage for major backend and app flows.
- Fully documented repository and build instructions.

## 3. Stakeholders and Roles

**Product Owner / Instructor:** d3feng (final approver)

**Development Team:**
- **Qinkai**  
  - Implements: backend post model + geolocation filtering  
  - Tests: verification flow  
  - Reviews: Android network integration
- **Gabriel**  
  - Implements: Android UI (RecyclerView feed, Compose layouts)  
  - Tests: UI interactions and navigation  
  - Reviews: moderation logic
- **Sean**  
  - Implements: user verification (email + token)  
  - Tests: backend authentication endpoints  
  - Reviews: API request handling in app
- **Matthew**  
  - Implements: voting and ranking logic  
  - Tests: feed sorting, local caching, and vote handling  
  - Reviews: post/reply endpoints
- **Olivia**  
  - Implements: moderation logic and admin dashboard (mobile view prototype)  
  - Tests: flagging and auto-hiding content  
  - Reviews: geolocation constraints

## 4. Key Features and Functional Requirements

### Core Features
- **Anonymous posting:** Users can share short posts (≤200 characters).
- **Replies:** Anonymous responses to posts.
- **Voting:** Upvote/downvote system for ranking content.
- **Geolocation filtering:** Feed limited to users within 10 km of a verified campus.
- **Email verification:** Token sent via email to confirm domain validity.
- **Moderation:** Auto-hide posts with ≤ -5 net score or flagged by users.
- **Feed sorting:** Ranked by score and recency (decay formula).

### Functional Requirements
- Backend REST API provides endpoints for CRUD operations, voting, and verification.
- App uses Retrofit or Volley for API requests.
- Android Location Services determine user coordinates.
- Verification handled via email + token flow (using backend SMTP test service).
- All user data anonymized; tokens and identifiers hashed before storage.

## 5. Data Model

**Post Table**

```sql
CREATE TABLE posts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  anon_id TEXT NOT NULL,
  content TEXT NOT NULL CHECK(length(content) <= 200),
  latitude REAL,
  longitude REAL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  score INTEGER DEFAULT 0,
  hidden BOOLEAN DEFAULT 0
);
```

**Reply Table**

```sql
CREATE TABLE replies (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
  anon_id TEXT NOT NULL,
  content TEXT NOT NULL CHECK(length(content) <= 200),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Verification Table**

```sql
CREATE TABLE verifications (
  email TEXT PRIMARY KEY,
  token TEXT,
  verified BOOLEAN DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 6. Architecture and Technology Stack

**Frontend (Mobile):** Android Studio (Kotlin + Jetpack Compose / XML UI)  
**Backend:** Flask (Python) with RESTful APIs  
**Database:** SQLite (development) → PostgreSQL (production-ready)  
**Networking:** Retrofit2 + OkHttp for API communication  
**Authentication:** Email verification via token (SMTP)  
**Location Services:** Android Fused Location Provider + backend radius filter  
**Testing:** JUnit (Android), pytest (backend)  
**Hosting (optional):** Render / local Docker container

### Example API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/post` | POST | Create new post |
| `/api/posts` | GET | Fetch posts near current location |
| `/api/vote/<id>` | POST | Vote on post |
| `/api/reply/<post_id>` | POST | Add reply |
| `/api/verify` | POST | Request email verification token |
| `/api/confirm/<token>` | GET | Confirm verification |

## 7. Testing and Validation Plan

**Testing Approach**
- **Unit tests:** Backend post, vote, and location logic; Android view models.
- **Integration tests:** API calls and JSON parsing from app to backend.
- **UI tests:** Espresso tests for feed display and navigation.
- **Location tests:** Simulated coordinates for Waterloo/Laurier separation.
- **Load tests:** Backend stress test with `locust`.
- **Verification tests:** Token expiry, invalid domains, and confirmation.

**Example Test Cases**
- Unverified user tries to post → 401 Unauthorized.
- Verified user posts → visible in feed.
- Laurier user cannot see Waterloo posts.
- Post with -6 votes auto-hides.
- Token expired after 15 minutes → 403 Forbidden.

**Tools:** JUnit, Espresso, pytest, Flask test client, SQLite memory DB.

## 8. Development Workflow and Branching

**Repository Workflow**
1. Create main issue “CampusYap Mobile MVP.”
2. Branch hierarchy:
   - `feature/android-ui`
   - `feature/backend-api`
   - `feature/verification`
   - `feature/moderation`
   - `feature/testing`
3. Subbranches for specific features (e.g., `feature/ui-feed`, `feature/api-create-post`).
4. All pull requests require review from a non-author teammate.
5. Merge approved changes into `develop`, then `main` after testing.

**Code Standards**
- Kotlin: follow Jetpack Compose best practices and Kotlin style guide.
- Python: follow PEP8.
- All commits reference relevant issue IDs.
- Document API endpoints in `docs/api.md`.
- No hardcoded secrets; use `.env` for configuration.

## 9. Acceptance Criteria

- Fully functional **Android app** with verified login and geolocation-based feed.
- Posts, replies, and votes update in real-time or via polling.
- All backend endpoints and app modules tested and documented.
- Clear repository structure with code reviews and CI checks.
- Prototype deployable locally or connected to hosted backend.

## Appendix: Design & Moderation Notes

- **Anonymity:** Each user session assigned a temporary UUID; no usernames stored.
- **Moderation:** Posts hidden (not deleted) once score ≤ -5 or flagged by users.
- **Ranking formula:**  
  `score = upvotes - downvotes - 0.1 * hours_since_post`.
- **Security:**  
  - Tokens hashed before insertion.  
  - Location queries rounded to 2 decimal places for privacy.
- **UI Guidelines:**  
  - Clean, minimal feed layout with Material 3 components.  
  - Tabbed navigation for “Top,” “New,” and “My Posts.”  
  - Consistent color palette optimized for readability in light/dark mode.
