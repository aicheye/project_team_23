# CampusYap User Stories

## Overview
User stories for CampusYap MVP organized across 4 one-week sprints. Each story includes acceptance criteria, story points (Fibonacci scale), and priority. Total capacity: ~50-60 story points across 4 sprints (~13-15 per sprint).

**Story Point Scale:**
- 1: < 2 hours (trivial)
- 2: 2-4 hours (simple)
- 3: 4-8 hours (moderate)
- 5: 1-2 days (complex)
- 8: 2-3 days (very complex)
- 13: 3-5 days (epic, should be split)

**Priority Levels:**
- P0: Blocking (MVP blocker, must complete for app to function)
- P1: Business Critical (core MVP features, essential for user experience)
- P2: High (important for MVP quality and usability)
- P3: Medium (valuable enhancements, can defer if needed)
- P4: Low (nice-to-have, post-MVP features)

---

## Sprint 1: Foundation & Backend Core (Week 1)
**Theme:** Set up project infrastructure, backend API, and database schema  
**Goal:** Functional backend with authentication and basic CRUD endpoints  
**Sprint Points Target:** 13-15

### US-1.1: Initialize Project Repository
**As a** developer  
**I want** to set up the Git repository with proper structure and CI  
**So that** the team can collaborate efficiently

**Story Points:** 2  
**Priority:** P0  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] Repository created with README, .gitignore, and license
- [ ] Directory structure: `/android`, `/backend`, `/docs`
- [ ] `.env.example` file with required environment variables
- [ ] GitHub Actions workflow for backend tests (pytest)
- [ ] Protected main branch with PR reviews required
- [ ] Initial commit merged to main

**Technical Notes:**
- Use `.gitignore` templates for Python and Android
- Document setup instructions in README

---

### US-1.2: Create Database Schema
**As a** backend developer  
**I want** to define and create database tables  
**So that** we can store posts, replies, votes, and verifications

**Story Points:** 3  
**Priority:** P0  
**Assignee:** Qinkai

**Acceptance Criteria:**
- [ ] SQLite database initialization script created
- [ ] Tables: `verifications`, `posts`, `replies`, `votes`, `flags`
- [ ] All constraints and foreign keys defined per domain model
- [ ] Migration script to create tables on first run
- [ ] Sample seed data for testing (5 posts, 10 replies)
- [ ] Database connection helper function implemented

**Technical Notes:**
- Use SQLAlchemy or raw SQL with parameterized queries
- Include CHECK constraints for content length, vote types

---

### US-1.3: Implement Email Verification Backend
**As a** backend developer  
**I want** to create endpoints for email verification  
**So that** users can verify their campus email addresses

**Story Points:** 5  
**Priority:** P0  
**Assignee:** Sean

**Acceptance Criteria:**
- [ ] POST `/api/verify` endpoint accepts email
- [ ] Validates email domain (uwaterloo.ca, mylaurier.ca)
- [ ] Generates 6-digit token and stores hashed version
- [ ] Sends email via SMTP (use test SMTP like Mailtrap)
- [ ] Token expires after 15 minutes
- [ ] GET `/api/confirm/<token>` validates and marks email verified
- [ ] Returns 200 with session token on success
- [ ] Returns 400/403 for invalid/expired tokens
- [ ] Unit tests for happy and error paths

**Technical Notes:**
- Use `secrets` module for token generation
- Hash tokens with SHA-256 before storage
- Email template: "Your CampusYap code is: {token}"

---

### US-1.4: Create Post Endpoint
**As a** backend developer  
**I want** to implement post creation API  
**So that** verified users can create anonymous posts

**Story Points:** 5  
**Priority:** P1  
**Assignee:** Olivia

**Acceptance Criteria:**
- [ ] POST `/api/post` endpoint accepts authenticated requests
- [ ] Validates content length (1-200 characters)
- [ ] Validates location is within campus geofence (10 km)
- [ ] Stores post with hashed anon_id, location, timestamp
- [ ] Returns post ID and success message
- [ ] Returns 400 for invalid content
- [ ] Returns 403 for out-of-bounds location
- [ ] Rate limit: max 10 posts/hour per anon_id
- [ ] Unit tests with mocked location data

**Technical Notes:**
- Use Haversine formula for distance calculation
- Round coordinates to 2 decimals

---

### US-1.5: Fetch Posts by Location
**As a** backend developer  
**I want** to implement feed endpoint with location filtering  
**So that** users can view nearby posts

**Story Points:** 5  
**Priority:** P1  
**Assignee:** Matthew

**Acceptance Criteria:**
- [ ] GET `/api/posts?lat=<lat>&lon=<lon>` endpoint
- [ ] Filters posts within 10 km of user location
- [ ] Excludes hidden posts (`hidden = 0`)
- [ ] Returns posts sorted by "Hot" (rank_score DESC)
- [ ] Response includes: id, content, score, created_at, reply_count
- [ ] Returns 403 if user is outside campus radius
- [ ] Pagination support: `?limit=20&offset=0`
- [ ] Unit tests with sample geographic data

**Technical Notes:**
- Calculate distance server-side for all posts
- Index on (latitude, longitude) for performance

---

**Sprint 1 Total:** 20 points (2× P0 blocking, 2× P1 business critical; can defer pagination features if needed)

---

## Sprint 2: Android App Foundation & Feed Display (Week 2)
**Theme:** Build Android UI and integrate with backend  
**Goal:** Functional Android app with verification and read-only feed  
**Sprint Points Target:** 13-15

### US-2.1: Android Project Setup
**As a** Android developer  
**I want** to initialize Android Studio project with dependencies  
**So that** the team can start building the UI

**Story Points:** 2  
**Priority:** P0  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] Android Studio project created (Kotlin, minSdk 26)
- [ ] Dependencies added: Retrofit, OkHttp, Gson, Compose/RecyclerView
- [ ] Build configuration: debug and release variants
- [ ] Permissions declared: INTERNET, ACCESS_FINE_LOCATION
- [ ] Base Activity and Navigation setup
- [ ] Initial commit with "Hello World" screen

**Technical Notes:**
- Use Jetpack Compose or XML layouts per team preference
- Add Retrofit converter factory for JSON

---

### US-2.2: Email Verification UI
**As a** user  
**I want** to verify my campus email in the app  
**So that** I can access CampusYap

**Story Points:** 5  
**Priority:** P0  
**Assignee:** Sean (backend) + Gabriel (UI)

**Acceptance Criteria:**
- [ ] Verification screen with email input field
- [ ] "Send Code" button triggers POST `/api/verify`
- [ ] Shows loading spinner while request processes
- [ ] Displays success message and token input screen
- [ ] Token input screen with 6-digit code field
- [ ] "Verify" button triggers GET `/api/confirm/<token>`
- [ ] On success, stores session token in SharedPreferences
- [ ] Navigates to main feed on successful verification
- [ ] Shows error toast for invalid email or token
- [ ] Espresso UI tests for happy path

**Technical Notes:**
- Use Material Design text fields with validation
- Store verified status locally to skip verification on relaunch

---

### US-2.3: Location Permission Request
**As a** user  
**I want** the app to request location permission  
**So that** I can view location-based posts

**Story Points:** 2  
**Priority:** P1  
**Assignee:** Olivia

**Acceptance Criteria:**
- [ ] On first launch after verification, request location permission
- [ ] Use Android runtime permission dialog
- [ ] If granted, store permission state
- [ ] If denied, show explanation dialog with "Settings" button
- [ ] Retry permission request if user navigates to settings
- [ ] Block feed access if permission denied
- [ ] Unit tests for permission flow logic

**Technical Notes:**
- Use `ActivityCompat.requestPermissions`
- Handle permission result in `onRequestPermissionsResult`

---

### US-2.4: Display Feed with RecyclerView
**As a** user  
**I want** to see a list of anonymous posts from nearby users  
**So that** I can browse campus discussions

**Story Points:** 5  
**Priority:** P1  
**Assignee:** Matthew

**Acceptance Criteria:**
- [ ] Feed screen with RecyclerView or LazyColumn
- [ ] Fetches posts from GET `/api/posts?lat=<>&lon=<>`
- [ ] Each post item shows: content, score, time ago, reply count
- [ ] Pull-to-refresh triggers new API call
- [ ] Shows loading spinner while fetching
- [ ] Shows empty state if no posts nearby
- [ ] Shows error message if API fails or user out of bounds
- [ ] Cached feed displayed on offline mode (optional)
- [ ] UI tests for list display and pull-to-refresh

**Technical Notes:**
- Use FusedLocationProviderClient for GPS coordinates
- Format timestamps as "5m ago", "2h ago", etc.

---

### US-2.5: Post Detail View
**As a** user  
**I want** to tap a post to see full details and replies  
**So that** I can read the full conversation

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] Tapping post in feed navigates to detail screen
- [ ] Detail screen shows post content, score, timestamp
- [ ] Fetches replies from GET `/api/replies/<post_id>` (future endpoint)
- [ ] Displays replies in nested list
- [ ] Back button returns to feed
- [ ] UI tests for navigation and detail display

**Technical Notes:**
- If replies endpoint not ready, show "Coming soon" message

---

### US-2.6: Backend: Feed sorting and indexing support
**As a** backend developer  
**I want** to add server-side sorting options and indexes to the feed endpoint  
**So that** the app can switch between Hot/New/Top efficiently

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Qinkai

**Acceptance Criteria:**
- [ ] GET `/api/posts` accepts `?sort=hot|new|top` and defaults to `hot`
- [ ] `hot`: sorts by `rank_score DESC`; `new`: `created_at DESC`; `top`: `score DESC`
- [ ] Pagination continues to work with `limit` and `offset`
- [ ] Suitable DB indexes added to support sorts and common filters (e.g., created_at, score)
- [ ] Unit tests verify ordering for each sort mode

**Technical Notes:**
- Expose sort param behind validation; fallback to `hot` on invalid input
- Create indexes with SQLite `CREATE INDEX IF NOT EXISTS` statements
- Keep rank calculation consistent with existing logic

---

**Sprint 2 Total:** 20 points (2× P0 blocking, 2× P1 business critical, 2× P2 high; can defer sorting/detail view if needed)

---

## Sprint 3: Voting, Posting, and Replies (Week 3)
**Theme:** Enable user interactions (create, vote, reply)  
**Goal:** Full CRUD functionality for posts and engagement features  
**Sprint Points Target:** 13-15

### US-3.1: Voting Backend
**As a** backend developer  
**I want** to implement voting endpoints  
**So that** users can upvote and downvote posts

**Story Points:** 5  
**Priority:** P1  
**Assignee:** Matthew

**Acceptance Criteria:**
- [ ] POST `/api/vote/<post_id>` accepts vote_type ("up" or "down")
- [ ] Validates user hasn't already voted (unique constraint)
- [ ] Increments or decrements post score
- [ ] Stores vote record with anon_id
- [ ] Returns new score
- [ ] Allows changing vote (update existing record, adjust score by ±2)
- [ ] Auto-hides post if score ≤ -5 (set hidden = 1)
- [ ] Returns 409 Conflict if trying to vote again without changing
- [ ] Unit tests for voting logic and auto-hide

**Technical Notes:**
- Use UPSERT or INSERT ... ON CONFLICT for vote changes
- Trigger check for hidden threshold after each vote

---

### US-3.2: Voting UI
**As a** user  
**I want** to upvote or downvote posts  
**So that** I can influence content ranking

**Story Points:** 3  
**Priority:** P1  
**Assignee:** Olivia

**Acceptance Criteria:**
- [ ] Upvote and downvote buttons on each post in feed
- [ ] Buttons trigger POST `/api/vote/<id>` with vote_type
- [ ] Score updates immediately in UI (optimistic update)
- [ ] Button color changes to indicate user's vote
- [ ] Shows toast "Voted!" on success
- [ ] Reverts UI if API call fails
- [ ] Tapping same button again shows "Already voted"
- [ ] UI tests for vote interaction

**Technical Notes:**
- Use Material icons: ▲ (upvote), ▼ (downvote)
- Store user's votes locally to persist button state

---

### US-3.3: Create Post UI
**As a** user  
**I want** to create a new anonymous post  
**So that** I can share thoughts with nearby users

**Story Points:** 5  
**Priority:** P1  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] Floating action button (FAB) in feed opens "New Post" screen
- [ ] Text input with 200-character limit and counter
- [ ] "Post" button triggers POST `/api/post` with content and location
- [ ] Shows loading spinner while posting
- [ ] On success, returns to feed and shows new post at top
- [ ] Shows error toast if out of bounds or API fails
- [ ] Draft saved locally if user navigates away (optional)
- [ ] UI tests for post creation flow

**Technical Notes:**
- Retrieve current GPS coordinates before posting
- Validate content length client-side

---

### US-3.4: Reply Backend
**As a** backend developer  
**I want** to implement reply endpoints  
**So that** users can respond to posts

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Sean

**Acceptance Criteria:**
- [ ] POST `/api/reply/<post_id>` accepts content and anon_id
- [ ] Validates content length (1-200 characters)
- [ ] Stores reply with timestamp
- [ ] Returns reply ID and success message
- [ ] GET `/api/replies/<post_id>` returns all replies for a post
- [ ] Replies ordered by created_at ASC
- [ ] Rate limit: max 20 replies/hour per anon_id
- [ ] Unit tests for reply creation and fetching

**Technical Notes:**
- No voting on replies in MVP
- Cascade delete: remove replies if parent post deleted

---

### US-3.5: Reply UI
**As a** user  
**I want** to reply to posts  
**So that** I can participate in discussions

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] "Reply" button in post detail screen
- [ ] Opens reply input dialog with text field
- [ ] "Send" button triggers POST `/api/reply/<post_id>`
- [ ] New reply appears at bottom of replies list
- [ ] Shows character counter (200 max)
- [ ] UI tests for reply submission

**Technical Notes:**
- Use BottomSheetDialog or AlertDialog for reply input

---

### US-3.6: Backend: Rate limiting enforcement
**As a** backend developer  
**I want** to enforce per-anon_id rate limits on posts and replies  
**So that** we reduce spam and align with product constraints

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Qinkai

**Acceptance Criteria:**
- [ ] Enforce `max 10 posts/hour` per anon_id for `/api/post`
- [ ] Enforce `max 20 replies/hour` per anon_id for `/api/reply/<post_id>`
- [ ] Return 429 Too Many Requests when limits exceeded (with retry-after header)
- [ ] Unit tests cover within-limit, at-limit, and over-limit scenarios

**Technical Notes:**
- Use DB counters with time window or a simple rolling window in SQL
- Consider indexed timestamps to keep queries fast; add indexes if needed

---

### US-3.7: Implement Session and Refresh Tokens
**As a** backend developer  
**I want** to implement JWT-based authentication with session and refresh tokens  
**So that** API requests are secure and we eliminate the current insecure client-side UUID approach

**Story Points:** 5  
**Priority:** P1  
**Assignee:** Sean

**Acceptance Criteria:**
- [ ] Replace current UUID-based auth with JWT tokens
- [ ] POST `/api/confirm/<token>` returns both access token (15 min expiry) and refresh token (7 day expiry)
- [ ] Access token contains claims: anon_id, email_hash, exp, iat
- [ ] All authenticated endpoints (POST `/api/post`, `/api/vote`, `/api/reply`, `/api/flag`) require valid access token in Authorization header
- [ ] POST `/api/refresh` endpoint accepts refresh token and returns new access token
- [ ] Refresh tokens stored in database with revocation support
- [ ] Invalid/expired tokens return 401 Unauthorized with appropriate error message
- [ ] Token verification middleware extracts anon_id from JWT claims
- [ ] Unit tests for token generation, validation, expiry, and refresh flow
- [ ] Documentation updated with authentication flow and header format

**Technical Notes:**
- Use PyJWT library for token generation and validation
- Store JWT secret in environment variable (JWT_SECRET_KEY)
- Use HS256 algorithm for signing
- Refresh token: store hashed version in DB with user mapping
- Authorization header format: `Bearer <access_token>`
- On refresh, optionally rotate refresh token for enhanced security
- Consider adding jti (JWT ID) claim for token revocation tracking

---

**Sprint 3 Total:** 27 points (4× P1 business critical for core interactions and security, 2× P2 high for replies and rate limiting)

---

## Sprint 4: Moderation, Polish, and Testing (Week 4)
**Theme:** Moderation features, bug fixes, and final testing  
**Goal:** Production-ready MVP with all acceptance criteria met  
**Sprint Points Target:** 10-13

### US-4.1: Flag/Report Backend
**As a** backend developer  
**I want** to implement flagging endpoints  
**So that** users can report inappropriate content

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Olivia

**Acceptance Criteria:**
- [ ] POST `/api/flag/<post_id>` accepts reason and anon_id
- [ ] Validates reason is one of: spam, harassment, inappropriate, other
- [ ] Increments post.flag_count
- [ ] Auto-hides post if flag_count ≥ 3 (set hidden = 1)
- [ ] Returns 409 if user already flagged this post
- [ ] Unit tests for flagging and auto-hide logic

**Technical Notes:**
- Store flags in `flags` table with unique constraint
- Future: admin dashboard to review flagged posts

---

### US-4.2: Flag/Report UI
**As a** user  
**I want** to report inappropriate posts  
**So that** harmful content can be removed

**Story Points:** 2  
**Priority:** P2  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] Long-press on post shows context menu with "Report" option
- [ ] Dialog shows flag reasons (spam, harassment, inappropriate, other)
- [ ] Tapping reason triggers POST `/api/flag/<post_id>`
- [ ] Shows toast "Thank you for reporting"
- [ ] Post remains visible until refresh (if < 3 flags)
- [ ] UI tests for report flow

**Technical Notes:**
- Use Material AlertDialog with radio buttons

---

### US-4.3: Feed Sorting Options
**As a** user  
**I want** to sort posts by Hot, New, or Top  
**So that** I can customize my feed view

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Matthew

**Acceptance Criteria:**
- [ ] Tab bar or dropdown with "Hot", "New", "Top" options
- [ ] Hot: fetches posts sorted by rank_score (default)
- [ ] New: sorts by created_at DESC
- [ ] Top: sorts by score DESC
- [ ] Selected sort preference saved locally
- [ ] Feed updates when switching tabs
- [ ] UI tests for tab switching

**Technical Notes:**
- Backend supports sorting via US-2.6; pass `?sort=hot|new|top` query param

---

### US-4.4: Auto-Refresh Feed
**As a** user  
**I want** the feed to auto-refresh every 30 seconds  
**So that** I see new posts without manual refresh

**Story Points:** 2  
**Priority:** P3  
**Assignee:** Matthew

**Acceptance Criteria:**
- [ ] Timer triggers GET `/api/posts` every 30 seconds when feed visible
- [ ] Only refreshes if app is in foreground
- [ ] Stops timer when navigating away from feed
- [ ] Minimal battery impact (cancel requests on pause)
- [ ] Unit tests for timer logic

**Technical Notes:**
- Use `Handler` or `CoroutineScope` with delay
- Cancel on `onPause`, restart on `onResume`

---

### US-4.5: End-to-End Testing
**As a** QA tester  
**I want** comprehensive test coverage  
**So that** the app is stable and reliable

**Story Points:** 5  
**Priority:** P1  
**Assignee:** All team members

**Acceptance Criteria:**
- [ ] Backend: pytest coverage ≥ 80% for all endpoints
- [ ] Android: JUnit tests for ViewModels and data layer
- [ ] Android: Espresso UI tests for main flows (verify, post, vote)
- [ ] Integration tests: app → backend (using test database)
- [ ] Load test: backend handles 100 concurrent requests
- [ ] Documentation: test plan and test report in `/docs`
- [ ] All tests passing in CI/CD

**Technical Notes:**
- Use Locust or pytest-benchmark for load tests
- Mock GPS coordinates in tests

---

### US-4.6: UI/UX Polish
**As a** user  
**I want** a clean, intuitive interface  
**So that** the app is pleasant to use

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Gabriel

**Acceptance Criteria:**
- [ ] Consistent Material 3 theming (colors, typography)
- [ ] Dark mode support
- [ ] Smooth animations (post creation, voting)
- [ ] Accessibility: content descriptions for screen readers
- [ ] Error states have helpful messages and retry buttons
- [ ] App icon and splash screen designed
- [ ] UI reviewed and approved by team

**Technical Notes:**
- Use Material Design color palettes
- Test with TalkBack for accessibility

---

### US-4.7: Documentation and Deployment
**As a** developer  
**I want** complete documentation  
**So that** others can run and extend the project

**Story Points:** 2  
**Priority:** P1  
**Assignee:** Sean

**Acceptance Criteria:**
- [ ] README with setup instructions (backend and Android)
- [ ] API documentation (endpoints, request/response examples)
- [ ] Architecture overview diagram
- [ ] Environment variable configuration guide
- [ ] Troubleshooting section
- [ ] License and contribution guidelines
- [ ] Backend deployed to Render or local Docker (optional)

**Technical Notes:**
- Use Postman collection for API documentation
- Include sample `.env` file

---

### US-4.8: Backend Performance & Geofence Tuning
**As a** backend developer  
**I want** to optimize query performance and validate geofence distance accuracy  
**So that** the feed remains responsive under expected load

**Story Points:** 3  
**Priority:** P2  
**Assignee:** Qinkai

**Acceptance Criteria:**
- [ ] Add or verify indexes on latitude, longitude, created_at, score where needed
- [ ] Benchmark feed query with 5k mock posts (<300ms target on dev machine)
- [ ] Validate Haversine distance accuracy against test coordinate pairs
- [ ] Document performance findings in `/docs/test_report.md`

**Technical Notes:**
- Use EXPLAIN QUERY PLAN for SQLite diagnostics
- Consider precomputing rank_score if heavy recalculation observed

---

**Sprint 4 Total:** 23 points (2× P1 for testing/docs, 4× P2 for moderation/polish, 1× P3 for auto-refresh; can defer P2/P3 items)

---

## Backlog (Post-MVP / Future Sprints)

### US-5.1: Direct Messaging
**Story Points:** 8  
**Priority:** P3  
Anonymous 1-to-1 messaging between users

### US-5.2: Image/Video Attachments
**Story Points:** 13  
**Priority:** P3  
Allow media uploads with posts

### US-5.3: Trending Topics/Hashtags
**Story Points:** 8  
**Priority:** P4  
Detect and display popular topics

### US-5.4: Push Notifications
**Story Points:** 8  
**Priority:** P3  
Notify users of replies to their posts

### US-5.5: Admin Dashboard
**Story Points:** 13  
**Priority:** P3  
Web interface for moderators to review flags

### US-5.6: User Profile (Anonymous Stats)
**Story Points:** 5  
**Priority:** P4  
Show user's post count, karma (without de-anonymizing)

### US-5.7: Multi-Campus Support
**Story Points:** 8  
**Priority:** P4  
Expand to other universities

---

## Summary by Sprint

| Sprint | Theme | Points | Stories |
|--------|-------|--------|---------|
| Sprint 1 | Backend Foundation | 20 | 5 stories (US-1.1 to US-1.5) |
| Sprint 2 | Android UI & Feed | 20 | 6 stories (US-2.1 to US-2.6) |
| Sprint 3 | Interactions (Vote, Post, Reply) | 27 | 7 stories (US-3.1 to US-3.7) |
| Sprint 4 | Moderation & Testing | 23 | 8 stories (US-4.1 to US-4.8) |
| **Total** | **MVP Complete** | **90** | **27 stories** |

**Notes:**
- Slightly over typical capacity (60-65 points for 5-person team)
- Buffer built in with P1/P2 stories that can be deferred
- Focus on P0 stories first each sprint to ensure MVP completion

---

## Definition of Done (DoD)

A story is considered "Done" when:
- [ ] Code is written and merged to main branch
- [ ] Unit tests written and passing (≥80% coverage for new code)
- [ ] UI tests written for user-facing features
- [ ] Code reviewed and approved by assigned reviewer
- [ ] Documentation updated (README, API docs, code comments)
- [ ] Manually tested on at least 2 Android devices/emulators
- [ ] No critical or high-priority bugs
- [ ] Acceptance criteria met and demo-able to product owner

---

## Sprint Ceremonies

### Sprint Planning (2 hours, start of sprint)
- Review and refine stories
- Assign stories to team members
- Break down large stories if needed
- Commit to sprint goal

### Sprint Review (1 hour, end of sprint)
- Demo completed stories to stakeholders
- Gather feedback
- Accept or reject stories

### Sprint Retrospective (1 hour, end of sprint)
- What went well?
- What could be improved?
- Action items for next sprint

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Location API quota exceeded | High | Use mock locations in development; cache results |
| Backend deployment delays | Medium | Focus on local testing; deploy in Sprint 4 if time |
| Team member unavailable | Medium | Pair programming; cross-train on features |
| Scope creep | High | Strict adherence to MVP; defer P2+ stories; focus on P0-P1 first |
| Android compatibility issues | Medium | Test on multiple API levels (26+); use emulators |

---

This user story document provides a complete roadmap for the 4-sprint CampusYap MVP, balancing ambition with realistic delivery timelines.
