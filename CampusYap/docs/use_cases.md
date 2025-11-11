# CampusYap Use Cases

## Overview
This document details the primary use cases for the CampusYap anonymous campus discussion app. Each use case describes interactions between actors (users, system) and the application to accomplish specific goals.

---

## UC-1: Email Verification and Account Setup

**Actor:** Unverified Student  
**Goal:** Verify campus email and gain access to CampusYap  
**Preconditions:** 
- User has installed the Android app
- User has a valid uwaterloo.ca or mylaurier.ca email address
- User has not previously verified this email

**Main Success Flow:**
1. User opens CampusYap app for the first time
2. System presents verification screen
3. User enters their campus email address
4. User taps "Send Verification Code"
5. System validates email domain (uwaterloo.ca or mylaurier.ca)
6. System generates unique 6-digit verification token
7. System sends token via email to provided address
8. System displays "Check your email" confirmation screen
9. User retrieves token from email inbox
10. User enters token in app
11. System validates token (checks expiry < 15 minutes)
12. System marks email as verified in database
13. System generates anonymous session ID (UUID)
14. System grants access to main feed
15. User sees success message and feed loads

**Alternative Flows:**

**5a. Invalid email domain**
- 5a1. System displays error "Please use a uwaterloo.ca or mylaurier.ca email"
- 5a2. User returns to step 3

**11a. Token expired**
- 11a1. System displays "Token expired. Request a new one."
- 11a2. User returns to step 4

**11b. Invalid token**
- 11b1. System displays "Invalid code. Try again."
- 11b2. User has 3 attempts before requiring new token
- 11b3. After 3 failed attempts, return to step 4

**Postconditions:**
- User email is verified and stored (hashed)
- Anonymous session ID is active
- User can access feed and create posts

**Business Rules:**
- Tokens expire after 15 minutes
- Each email can only verify once per 24 hours
- Maximum 3 verification attempts per token

---

## UC-2: View Location-Based Feed

**Actor:** Verified User  
**Goal:** Browse anonymous posts from nearby campus users  
**Preconditions:**
- User is verified (completed UC-1)
- User has granted location permissions to app
- User is within or near campus boundaries

**Main Success Flow:**
1. User opens CampusYap app
2. System requests current GPS coordinates from Android Location Services
3. User's device provides latitude/longitude
4. System rounds coordinates to 2 decimal places for privacy
5. System sends API request to backend with coordinates
6. Backend filters posts within 10km radius
7. Backend ranks posts by score and recency formula: `score - (0.1 * hours_since_post)`
8. Backend returns JSON array of visible posts
9. System parses posts and populates RecyclerView/Compose LazyColumn
10. User sees list of posts with content, score, timestamp, reply count
11. User can scroll through feed
12. User can pull-to-refresh to fetch new posts

**Alternative Flows:**

**2a. Location permission denied**
- 2a1. System displays "Location access required to view campus feed"
- 2a2. System prompts user to grant permission in settings
- 2a3. If permission granted, resume at step 2
- 2a4. If denied, user cannot access feed

**2b. Location services disabled**
- 2b1. System displays "Please enable location services"
- 2b2. System provides button to open device location settings
- 2b3. When enabled, resume at step 2

**6a. No posts within radius**
- 6a1. System displays "No yaps nearby. Be the first to post!"
- 6a2. User sees empty state illustration

**6b. User is outside campus area**
- 6b1. Backend returns 403 Forbidden "Outside verified campus region"
- 6b2. System displays "You must be on campus to view posts"

**Postconditions:**
- Feed displays current posts visible to user
- Posts are cached locally for offline viewing (optional enhancement)
- User's location is not stored permanently

**Business Rules:**
- Feed updates every 30 seconds via polling or manual refresh
- Only posts with `hidden = 0` are visible
- Posts from same campus only (UW posts not visible to Laurier users beyond 10km)

---

## UC-3: Create Anonymous Post

**Actor:** Verified User  
**Goal:** Share a short anonymous message visible to nearby users  
**Preconditions:**
- User is verified and logged in
- User has location enabled
- User is within campus radius

**Main Success Flow:**
1. User taps "+" or "Create Yap" button in feed
2. System presents post creation screen
3. User types message content (max 200 characters)
4. System displays character counter (200 - length)
5. User taps "Post" button
6. System validates content length ≤ 200 characters
7. System retrieves current GPS coordinates
8. System generates anonymous ID for this post (UUID)
9. System sends POST request to `/api/post` with:
   - content
   - latitude (rounded)
   - longitude (rounded)
   - anon_id (hashed)
10. Backend validates location within campus geofence
11. Backend inserts post into database with `score = 0`
12. Backend returns post ID and success message
13. System displays "Posted!" confirmation
14. System returns user to feed
15. New post appears at top of feed
16. Other nearby users see post on next refresh

**Alternative Flows:**

**6a. Content exceeds 200 characters**
- 6a1. System disables "Post" button
- 6a2. Character counter displays negative number in red
- 6a3. User must edit content before posting

**6b. Content is empty or only whitespace**
- 6b1. System displays "Cannot post empty message"
- 6b2. User returns to step 3

**10a. Location outside campus radius**
- 10a1. Backend returns 403 "Outside campus boundary"
- 10a2. System displays "You must be on campus to post"
- 10a3. User cancels post

**12a. Network error**
- 12a1. System displays "Connection failed. Try again."
- 12a2. System stores post locally as draft (optional)
- 12a3. User can retry or cancel

**Postconditions:**
- Post is stored in database with location and timestamp
- Post is visible to users within 10km radius
- User's anonymous ID is not linked to verified email

**Business Rules:**
- Rate limit: Max 10 posts per user per hour
- Content must not be empty
- Location must be within defined campus polygon or 10km radius

---

## UC-4: Reply to Post

**Actor:** Verified User  
**Goal:** Add an anonymous reply to an existing post  
**Preconditions:**
- User is verified and viewing feed
- Target post exists and is not hidden
- User is within location radius of post

**Main Success Flow:**
1. User taps on a post to view details
2. System navigates to post detail screen
3. System fetches and displays all replies for this post
4. User taps "Reply" button
5. System presents reply input dialog/screen
6. User types reply content (max 200 characters)
7. User taps "Send"
8. System validates content length ≤ 200 characters
9. System generates anonymous ID for this reply (UUID)
10. System sends POST request to `/api/reply/<post_id>` with:
    - content
    - anon_id (hashed)
11. Backend inserts reply into replies table
12. Backend returns reply ID and timestamp
13. System appends reply to post detail view
14. System displays "Reply posted" confirmation
15. Reply is immediately visible to user
16. Other users see reply on next refresh

**Alternative Flows:**

**8a. Content exceeds 200 characters**
- 8a1. System displays "Reply too long (max 200 characters)"
- 8a2. User returns to step 6

**8b. Content is empty**
- 8b1. System displays "Cannot post empty reply"
- 8b2. User returns to step 6

**11a. Original post was deleted or hidden**
- 11a1. Backend returns 404 "Post not found"
- 11a2. System displays "This post is no longer available"
- 11a3. System returns user to feed

**12a. Network error**
- 12a1. System displays "Failed to post reply"
- 12a2. User can retry or cancel

**Postconditions:**
- Reply is stored in database linked to parent post
- Reply count for parent post increments by 1
- Reply is visible in post detail view

**Business Rules:**
- Rate limit: Max 20 replies per user per hour
- Replies do not affect parent post score
- Replies use separate anonymous IDs from posts

---

## UC-5: Vote on Post

**Actor:** Verified User  
**Goal:** Upvote or downvote a post to influence its ranking  
**Preconditions:**
- User is verified and viewing feed
- Target post exists and is visible
- User has not previously voted on this post

**Main Success Flow:**
1. User views post in feed
2. User taps upvote (▲) or downvote (▼) button
3. System sends POST request to `/api/vote/<post_id>` with:
   - vote_type: "up" or "down"
   - anon_id (hashed)
4. Backend checks if user has already voted on this post
5. Backend increments or decrements post score
6. Backend stores vote record to prevent duplicate voting
7. Backend returns new score
8. System updates post score in UI immediately
9. Vote button changes color to indicate user's vote
10. If score ≤ -5, backend sets `hidden = 1`
11. If hidden, post disappears from feed

**Alternative Flows:**

**4a. User already voted**
- 4a1. Backend returns 409 Conflict "Already voted"
- 4a2. System displays "You've already voted on this"

**4b. User changes vote (upvote to downvote or vice versa)**
- 4b1. Backend updates vote record
- 4b2. Backend adjusts score by ±2 (removes old vote, applies new)
- 4b3. System updates UI with new score and button state

**10a. Post reaches hide threshold**
- 10a1. Backend marks post as `hidden = 1`
- 10a2. System removes post from feed with animation
- 10a3. System displays toast "Post hidden due to low score"

**Postconditions:**
- Post score is updated in database
- User's vote is recorded
- Feed ranking adjusts based on new score
- Hidden posts are excluded from future queries

**Business Rules:**
- One vote per user per post
- Upvote: score += 1
- Downvote: score -= 1
- Posts with score ≤ -5 are auto-hidden
- Users can change their vote once per post

---

## UC-6: Flag Post for Moderation

**Actor:** Verified User  
**Goal:** Report inappropriate or spam content  
**Preconditions:**
- User is verified and viewing feed
- Target post exists and is visible
- User has not previously flagged this post

**Main Success Flow:**
1. User long-presses on a post
2. System displays context menu with "Report" option
3. User selects "Report"
4. System presents flag reason dialog:
   - Spam
   - Harassment
   - Inappropriate content
   - Other
5. User selects reason
6. System sends POST request to `/api/flag/<post_id>` with:
   - reason
   - anon_id (for abuse tracking)
7. Backend increments flag counter for post
8. If flags ≥ 3, backend sets `hidden = 1`
9. Backend returns success
10. System displays "Thank you for reporting"
11. Post remains visible to user until refresh (if < 3 flags)
12. If ≥ 3 flags, post disappears on next refresh

**Alternative Flows:**

**6a. User already flagged this post**
- 6a1. Backend returns 409 "Already flagged"
- 6a2. System displays "You've already reported this post"

**8a. Post reaches flag threshold**
- 8a1. Backend immediately hides post
- 8a2. Backend adds to moderation queue for admin review
- 8a3. System removes post from feed

**Postconditions:**
- Flag is recorded in database
- Post flag count increments
- If threshold met, post is hidden from feed
- Moderator queue is updated (if implemented)

**Business Rules:**
- One flag per user per post
- 3 flags = auto-hide
- Admins can review and restore falsely flagged posts

---

## UC-7: Auto-Hide Low-Scoring Posts

**Actor:** System (automated process)  
**Goal:** Remove low-quality content from feed  
**Preconditions:**
- Post exists in database
- Post has received votes

**Main Success Flow:**
1. User downvotes a post (triggers score update)
2. Backend calculates new score
3. Backend checks if `score ≤ -5`
4. If condition met, backend updates `hidden = 1`
5. Backend updates `updated_at` timestamp
6. Post is excluded from `/api/posts` query results
7. All users' feeds no longer show this post after refresh
8. Post remains in database for moderation review

**Alternative Flows:**

**3a. Score improves above threshold**
- 3a1. If hidden post receives upvotes bringing score > -5
- 3a2. Backend can optionally restore `hidden = 0` (admin decision)

**Postconditions:**
- Post is hidden from public feed
- Post can be reviewed by moderators
- Post can be permanently deleted or restored

**Business Rules:**
- Hidden threshold: score ≤ -5
- Hidden posts not deleted, only filtered from queries
- Admins can manually unhide posts

---

## UC-8: Check User Location on App Open

**Actor:** System, Verified User  
**Goal:** Ensure user is within valid campus region  
**Preconditions:**
- User is verified
- User opens app or pulls to refresh feed

**Main Success Flow:**
1. User opens app or pulls to refresh
2. System requests GPS coordinates
3. Android Location Services returns coordinates
4. System sends coordinates to backend with feed request
5. Backend calculates distance from known campus points:
   - UWaterloo: (43.4723, -80.5449)
   - Laurier: (43.4747, -80.5255)
6. Backend checks if distance ≤ 10 km from either campus
7. If within radius, backend returns filtered posts
8. System displays feed normally

**Alternative Flows:**

**6a. User outside campus radius**
- 6a1. Backend returns 403 Forbidden
- 6a2. System displays "You must be on campus to use CampusYap"
- 6a3. Feed remains empty or shows cached posts (read-only)

**6b. Location accuracy too low**
- 6b1. If accuracy > 100 meters, system requests higher precision
- 6b2. System may prompt user to enable high-accuracy mode

**2a. Location permission revoked**
- 2a1. System displays permission prompt
- 2a2. If user declines, restrict to view-only mode or logout

**Postconditions:**
- User location is validated
- Posts are filtered by proximity
- Out-of-range users cannot interact with feed

**Business Rules:**
- Location checked on every feed load
- 10 km radius enforced server-side
- Coordinates rounded to 2 decimals before storage

---

## UC-9: Sort Feed by Score and Recency

**Actor:** Verified User  
**Goal:** View most relevant or newest posts first  
**Preconditions:**
- User is viewing feed
- Posts exist in database

**Main Success Flow:**
1. User opens feed (default sort: "Hot")
2. Backend applies ranking formula:
   ```
   rank_score = score - (0.1 * hours_since_post)
   ```
3. Backend orders posts by `rank_score DESC`
4. System displays posts in ranked order
5. User can tap "New" tab to switch sort
6. System requests posts ordered by `created_at DESC`
7. Backend returns chronological list
8. System updates feed display
9. User can tap "Top" tab for highest score
10. Backend returns posts ordered by `score DESC`

**Alternative Flows:**

**5a. User selects "My Posts" tab (future enhancement)**
- 5a1. System filters to posts matching user's anon_id
- 5a2. User sees only their own posts

**Postconditions:**
- Feed displays posts in requested sort order
- User preference is saved locally

**Business Rules:**
- Default sort: "Hot" (score with time decay)
- Decay rate: -0.1 per hour
- Tabs: Hot, New, Top

---

## UC-10: Session Management and Anonymous IDs

**Actor:** System  
**Goal:** Maintain user anonymity while tracking session activity  
**Preconditions:**
- User has verified email

**Main Success Flow:**
1. After verification, system generates UUID for session
2. System stores UUID in Android SharedPreferences
3. System hashes UUID before sending to backend
4. Backend uses hashed UUID as `anon_id` in posts/votes
5. Backend never stores plaintext UUIDs or links to email
6. System uses same UUID for all posts/votes in session
7. On app reinstall or clear data, new UUID is generated
8. Previous posts remain anonymous and unlinked

**Alternative Flows:**

**6a. User manually resets session (optional feature)**
- 6a1. User selects "New Anonymous ID" in settings
- 6a2. System generates new UUID
- 6a3. User's future posts use new ID
- 6a4. Old posts remain under previous ID

**Postconditions:**
- User actions are pseudonymous but consistent within session
- Email and UUID are never stored together
- Backend cannot link posts to verified emails

**Business Rules:**
- One UUID per app installation
- UUIDs are hashed (SHA-256) before transmission
- No IP logging or persistent tracking

---

## Summary

These use cases define the core interactions for CampusYap's MVP. They cover:
- **Authentication:** Email verification (UC-1)
- **Content viewing:** Location-based feed (UC-2), sorting (UC-9)
- **Content creation:** Posts (UC-3), replies (UC-4)
- **Engagement:** Voting (UC-5), flagging (UC-6)
- **Moderation:** Auto-hiding (UC-7)
- **Privacy:** Location validation (UC-8), anonymity (UC-10)

All use cases are designed to be implementable within a 4-sprint timeline with clear acceptance criteria for testing.
