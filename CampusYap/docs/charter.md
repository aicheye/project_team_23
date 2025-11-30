# CampusYap Project Charter

## 1. Project Overview

**Project Name:** CampusYap (Android Anonymous Campus Feed)

**Purpose:**  
Develop a **mobile-first, location-aware anonymous discussion app** for University of Waterloo and Wilfrid Laurier students. The Android application will allow verified campus members to post, reply, and react anonymously to short, text-based messages (yaps) within a defined geographic radius. Only users in the same verified region can view or interact with posts.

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

**Product Owner / Instructor:** d3feng
- Final approver of features, scope, and deliverables.
- Resolves conflicts, prioritizes backlog, and ensures MVP goals are met.

**Development Team:**

| Team Member | Implements | Tests | Reviews |
|-------------|------------|-------|--------|
| Qinkai | Android post detail screen, reply UI, BottomSheet/AlertDialog reply input, backend reply integration | UI and navigation tests for post detail and replies, Espresso tests, edge cases for replies | Pull requests for UI components, backend integration of reply endpoints, Android feed navigation |
| Gabriel | Android feed UI (RecyclerView/LazyColumn), post creation screen (FAB), new post UI, UI polish, dark mode, Material 3 theming | Espresso UI tests for feed display, pull-to-refresh, post creation, accessibility, dark mode, UI polish | UI-related pull requests, styling consistency, Retrofit API integration with view models |
| Sean | Backend email verification (POST `/api/verify`, GET `/api/confirm/<token>`), reply endpoints (POST `/api/reply`, GET `/api/replies`), backend integration, CI workflow | Backend unit & integration tests, verification token expiry, error handling, reply creation/fetching, load tests | Backend pull requests (email verification, reply endpoints, authentication), API integration PRs for Android team |
| Matthew | Voting and ranking logic (backend POST `/api/vote`), feed sorting (Hot/New/Top), pagination, auto-refresh, caching, optimistic UI updates | Voting logic unit tests, feed sorting validation, auto-hide threshold tests, auto-refresh timer logic, backend-app consistency | Backend voting PRs, feed sorting implementation, integration with Android feed UI |
| Olivia | Post moderation (flag/report backend endpoints, auto-hide logic), moderation UI (long-press report dialog, reason selection), location permission flow, abuse prevention logic | Flagging & auto-hide backend tests, moderation UI tests, location permission scenarios | Pull requests for moderation features, location handling, backend abuse prevention |

**All Team Members**
- Participate in sprint reviews, backlog refinement, and QA testing.
- Ensure end-to-end test coverage for critical flows (verification, post/reply, voting, feed display).
- Contribute to documentation, code comments, and setup guides.
- Conduct peer code reviews for non-author team members’ PRs before merging.

## 4. Key Features and Functional Requirements

### Core Features

- **Anonymous posting:** Users can share short posts (200 characters).
- **Replies:** Anonymous responses to posts.
- **Voting:** Upvote/downvote system for ranking content.
- **Geolocation filtering:** Feed limited to users within 10 km of a verified campus.
- **Email verification:** Token sent via email to confirm domain validity.
- **Moderation:** Auto-hide posts with â‰¤ -5 net score or flagged by users.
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
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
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
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
  anon_id TEXT NOT NULL,
  content TEXT NOT NULL CHECK(length(content) <= 200),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Verification Table**

```sql
CREATE TABLE verifications (
  device TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  token TEXT NOT NULL,
  verified BOOLEAN DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP NOT NULL DEFAULT (CURRENT_TIMESTAMP + INTERVAL 15 MINUTE)
);
```

## 6. Architecture and Technology Stack

**Frontend (Mobile):** Android Studio (Kotlin + Jetpack Compose / XML UI)  
**Backend:** Flask (Python) with RESTful APIs  
**Database:** SQLite (development) â†’ PostgreSQL (production-ready)  
**Networking:** Retrofit2 + OkHttp for API communication  
**Authentication:** Email verification via token (SMTP)  
**Location Services:** Android Fused Location Provider + backend radius filter  
**Testing:** JUnit (Android), pytest (backend)  
**Hosting (optional):** Render / local Docker container

### Example API Endpoints

| Endpoint               | Method | Description                       |
| ---------------------- | ------ | --------------------------------- |
| `/api/post`            | POST   | Create new post                   |
| `/api/posts`           | GET    | Fetch posts near current location |
| `/api/vote/<id>`       | POST   | Vote on post                      |
| `/api/reply/<post_id>` | POST   | Add reply                         |
| `/api/verify`          | POST   | Request email verification token  |
| `/api/confirm/<token>` | GET    | Confirm verification              |

## 7. Assumptions and Constraints

### Assumptions

- **User Base:** Target users have Android devices (API level 26+, Android 8.0 Oreo or newer).
- **Network Access:** Users maintain stable internet connectivity on campus networks or cellular data.
- **Email Access:** Students can receive and access email verification tokens within 15 minutes.
- **Location Services:** Users grant location permissions. Android Location Services return accurate coordinates.
- **Campus Coverage:** Wi-Fi and cellular signals provide adequate coverage across both campuses.
- **User Behavior:** Students will self-moderate through voting. Most users act in good faith when flagging content.
- **Development Environment:** Team has access to Android Studio, Python development tools, and testing devices/emulators.
- **Timeline:** Four one-week sprints provide sufficient time for MVP completion with current team capacity.

### Constraints

**Technical Constraints**

- **Platform:** Android only. No iOS or web version in MVP scope.
- **Database:** SQLite for development limits concurrent write operations. Production PostgreSQL migration required for scale.
- **Location Precision:** GPS accuracy varies indoors. Coordinates rounded to 2 decimals (~1 km precision) for privacy.
- **Rate Limiting:** Backend enforces 10 posts/hour per user to prevent spam.
- **Offline Mode:** Limited functionality. Posts require network connectivity to submit.
- **Authentication:** Email verification only. No OAuth or social login in MVP.

**Resource Constraints**

- **Team Size:** Five developers with varying experience levels.
- **Timeline:** 4-week development window. No buffer for major scope changes.
- **Budget:** Zero budget. All services must be free tier (SMTP testing, hosting).
- **Testing Devices:** Limited to team members' personal devices and Android emulators.
- **Backend Hosting:** Free tier hosting (Render/Docker) limits concurrent users and uptime guarantees.

**Regulatory and Policy Constraints**

- **Privacy Laws:** Must comply with Canadian privacy standards (PIPEDA). No personal data stored beyond hashed identifiers.
- **University Policy:** Cannot guarantee university approval for campus deployment. App distributed informally for demonstration.
- **Content Moderation:** No legal team to review flagged content. Automated moderation only.
- **Age Restrictions:** Assumes all users are 18+ university students.

**Design Constraints**

- **Anonymity Requirement:** Cannot link posts to verified emails. Limits accountability for harassment.
- **Character Limit:** 200 characters restricts nuanced discussion.
- **Geofencing:** 10 km radius excludes off-campus students and co-op placements.
- **No Edit Function:** Posts cannot be edited after submission to preserve conversation integrity.
- **Single Campus View:** Users see only one campus at a time based on their location.

## 8. Risk Management

### High-Priority Risks

**Risk 1: Location Permission Denial**

- **Likelihood:** Medium
- **Impact:** Critical (blocks core functionality)
- **Mitigation:** Clear permission rationale dialog. Fallback to last known location with warning banner. Educational onboarding explaining location necessity.
- **Contingency:** Allow users to manually select campus if permission denied. Less accurate but maintains functionality.

**Risk 2: Email Verification Failures**

- **Likelihood:** Medium
- **Impact:** High (prevents user onboarding)
- **Mitigation:** Use reliable SMTP service (Mailtrap for testing, SendGrid free tier for production). Implement retry mechanism with exponential backoff. Test with both uwaterloo.ca and mylaurier.ca domains.
- **Contingency:** Manual approval process for stuck verifications during testing phase.

**Risk 3: Abuse and Harassment**

- **Likelihood:** High
- **Impact:** High (damages user trust, potential legal issues)
- **Mitigation:** Implement auto-hide at -5 score and 3 flags. Clear community guidelines. Rate limiting on posts/replies. Hash all identifiers to prevent targeted harassment.
- **Contingency:** Manual moderation queue. Ability to ban anon_id patterns. Emergency kill switch to disable posting.

**Risk 4: Backend Performance Under Load**

- **Likelihood:** Medium
- **Impact:** High (poor user experience)
- **Mitigation:** Load testing with Locust (100 concurrent users). Database indexing on latitude/longitude and created_at. Implement caching for feed requests.
- **Contingency:** Rate limiting at API gateway. Pagination to reduce payload size. Fallback to cached data.

### Medium-Priority Risks

**Risk 5: GPS Spoofing**

- **Likelihood:** Low
- **Impact:** Medium (allows non-campus users)
- **Mitigation:** Cross-reference with IP geolocation. Require sustained location within radius. Flag suspicious patterns.
- **Contingency:** Manual review of flagged accounts. IP-based blocking for repeat offenders.

**Risk 6: Team Member Unavailability**

- **Likelihood:** Medium
- **Impact:** Medium (delays sprint delivery)
- **Mitigation:** Cross-training on critical features. Pair programming sessions. Clear documentation. Bi-weekly stand-ups.
- **Contingency:** Reassign tasks to available team members. Defer P1/P2 features to maintain P0 completion.

**Risk 7: Database Migration Issues**

- **Likelihood:** Low
- **Impact:** Medium (data loss risk)
- **Mitigation:** Test migration scripts on sample data. Use SQLAlchemy migrations. Version control for schema changes.
- **Contingency:** Rollback scripts prepared. Export/import utilities. Keep SQLite as development fallback.

**Risk 8: Android Fragmentation**

- **Likelihood:** Medium
- **Impact:** Low (inconsistent UI/behavior)
- **Mitigation:** Target API 26+ (covers 95%+ devices). Test on multiple screen sizes and Android versions. Use Material 3 components.
- **Contingency:** Device-specific bug tracker. Warn users of unsupported features on older devices.

### Low-Priority Risks

**Risk 9: Scope Creep**

- **Likelihood:** Medium
- **Impact:** Low (delays, burnout)
- **Mitigation:** Strict adherence to MVP scope. P0 features only. Product owner approves all changes.
- **Contingency:** Park new features in backlog. Sprint retrospectives to realign expectations.

**Risk 10: Third-Party Service Downtime**

- **Likelihood:** Low
- **Impact:** Low (temporary disruption)
- **Mitigation:** Use reliable free-tier services. Monitor status pages. Implement retry logic.
- **Contingency:** Queue email verifications. Display service status to users.

### Risk Response Strategies

- **Weekly risk reviews** in sprint planning
- **Risk register** maintained in project documentation
- **Escalation path:** Team lead â†' Product Owner for critical issues
- **Post-incident reviews** for any production issues

## 9. Testing and Validation Plan

**Testing Approach**

- **Unit tests:** Backend post, vote, and location logic; Android view models.
- **Integration tests:** API calls and JSON parsing from app to backend.
- **UI tests:** Espresso tests for feed display and navigation.
- **Location tests:** Simulated coordinates for Waterloo/Laurier separation.
- **Load tests:** Backend stress test with `locust`.
- **Verification tests:** Token expiry, invalid domains, and confirmation.

**Example Test Cases**

- Unverified user tries to post â†’ 401 Unauthorized.
- Verified user posts â†’ visible in feed.
- Laurier user cannot see Waterloo posts.
- Post with -6 votes auto-hides.
- Token expired after 15 minutes â†’ 403 Forbidden.

**Tools:** JUnit, Espresso, pytest, Flask test client, SQLite memory DB.

## 8. Development Workflow and Branching

**Repository Workflow**

1. Create main issue â€œCampusYap Mobile MVP.â€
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

## 11. Acceptance Criteria

**Functional Acceptance**

- Fully functional **Android app** with verified login and geolocation-based feed.
- Posts, replies, and votes update in real-time or via polling.
- All backend endpoints and app modules tested and documented.
- Clear repository structure with code reviews and CI checks.
- Prototype deployable locally or connected to hosted backend.

**Quality Acceptance**

- Backend test coverage ≥ 80% for all endpoints.
- Android unit tests cover all ViewModels and data layer logic.
- Zero critical or high-severity bugs at release.
- Load test confirms 100 concurrent users handled without errors.
- All P0 user stories completed and demo-ready.

**Documentation Acceptance**

- README provides complete setup instructions for both backend and Android.
- API documentation includes request/response examples for all endpoints.
- Architecture diagram shows component relationships.
- Code comments explain complex logic (geolocation, ranking formula).

## 12. Project Signoff

**Signoff Authority**

This charter requires approval from:

**Approver:** d3feng  
**Date:** **\*\***\_\_\_**\*\***  
**Signature:** **\*\***\_\_\_**\*\***

**Development Team Member:** Qinkai  
**Date:** 11/10/2025  
**Signature:** Q1

**Development Team Member:** Sean
**Date:** 11/11/2025
**Signature:** Sean Yang

**Development Team Member:** Gabriel
**Date:** 11/10/25
**Signature:** GY

**Development Team Member:** Matthew
**Date:** 11/11/2025
**Signature:** Matthew Yang

**Development Team Member:** Olivia
**Date:** 11/11/2025
**Signature:** Olivia Yi

**Approval Conditions**

- All sections reviewed and accepted without modifications.
- Team confirms commitment to scope, timeline, and deliverables.
- Assumptions and constraints acknowledged by all stakeholders.
- Risk mitigation strategies agreed upon.

**Change Control**
Any modifications to scope, objectives, or success criteria after signoff require:

1. Written change request submitted to Product Owner
2. Impact assessment (timeline, resources, risks)
3. Team vote (majority approval required)
4. Product Owner final approval
5. Updated charter versioning

---

## Appendix: Design & Moderation Notes

- **Anonymity:** Each user session assigned a temporary UUID; no usernames stored.
- **Moderation:** Posts hidden (not deleted) once score â‰¤ -5 or flagged by users.
- **Ranking formula:**  
  `score = upvotes - downvotes - 0.1 * hours_since_post`.
- **Security:**
  - Tokens hashed before insertion.
  - Location queries rounded to 2 decimal places for privacy.
- **UI Guidelines:**
  - Clean, minimal feed layout with Material 3 components.
  - Tabbed navigation for Top, New, and My Posts.
  - Consistent color palette optimized for readability in light/dark mode.
