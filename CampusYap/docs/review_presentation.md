# CampusYap — Final Sprint Review (10%)

- Team: Matthew · Olivia · Gabriel · Qinkai · Sean
- Date: 2 Dec 2025
- Repos: `CampusYap` (Android) & `CampusYap-Backend` (Flask)

---

## Agenda

1. What we built (MVP scope recap)
2. Architecture overview (Android + Backend)
3. Increment summary (this sprint) + live demo
4. Velocity and delivery summary
5. Quality: testing, coverage, stability
6. Stakeholder feedback and changes
7. Risks, decisions, and next steps

---

## Problem & Solution

- Problem: Students want an anonymous, location-based way to share short posts with peers on campus, with lightweight moderation.
- Solution: CampusYap — a campus-scoped anonymous feed with posting, replies, voting, flagging, and geofenced visibility.

---

## Architecture Overview

- Android (Kotlin):
  - Email verification flow, location permission, feed UI (RecyclerView/Compose), post creation, voting, replies, flagging.
  - Local session UUID; preferences for sort mode; uses Fused Location for coordinates.
- Backend (Flask + SQLAlchemy + SQLite by default):
  - Endpoints: verify, confirm, posts (CRUD-lite), replies, votes, flags, health.
  - Domain entities: `Verification`, `Post`, `Reply`, `Vote`, `Flag` (see `docs/domain_model.md`).
  - Privacy: coordinates rounded; anon_id hashed server-side; no email↔post linkage.
- Ranking & Geofence:
  - 10 km radius around UWaterloo/Laurier.
  - Hot ranking: `rank_score = score - 0.1 × hours_since_post` (see `docs/api.md`).

---

## Increment Summary (Final Sprint)

Delivered since last review (highlights):
- Backend
  - Posts: create within geofence, validation, privacy rounding, error handling.
  - Replies: create and list per post.
  - Voting: up/down, change vote, auto-hide at score ≤ -5.
  - Flagging: reasons, unique per user, threshold hide; moderation-ready.
  - Feed: location filtering, Hot/New/Top sorting, pagination.
  - Rate limits: 10 posts/hour; 20 replies/hour (429 + Retry-After).
  - Health/status and verification endpoints solidified.
- Android
  - Verification UI, location permission flow, feed list with post item states.
  - Post creation with char limit; optimistic UI updates for votes.
  - Post detail + replies; flag/report flow.
- Docs & Tests
  - API reference complete (`docs/api.md`).
  - Backend tests passing; coverage at ~80% (see Test slide).

What’s pending/polish (non-blocking for demo):
- Final UI polish, dark mode touch-ups.
- Auto-refresh timer on feed (30s) rollout.

---

## Live Demo Plan (5–7 min)

1) Start backend

```bash
cd CampusYap-Backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py  # serves on http://localhost:5000
```

2) Seed a verified device (for smooth demo)

- The email token is hashed in DB; to skip email roundtrip, pre-mark a device as verified.
- Choose a device id, e.g., `demo-device-001`.

```bash
python - <<'PY'
from hashlib import sha256
from datetime import datetime, timedelta, timezone
from src.app import create_app
from src.models import db, Verification
app = create_app()
with app.app_context():
    device = 'demo-device-001'
    v = Verification(
        device_id=sha256(device.encode()).hexdigest(),
        email='demo@uwaterloo.ca',
        verified=True,
        expires_at=datetime.now(timezone.utc)+timedelta(days=1)
    )
    db.session.merge(v)
    db.session.commit()
    print('Seeded:', device)
PY
```

3) Quick API health check

```bash
curl http://localhost:5000/api/health | jq .
```

4) Run Android app (emulator or device)

```bash
cd ../CampusYap
./gradlew assembleDebug installDebug
# Then launch the app on an emulator/device
```

5) Demo flow (happy path)
- Feed loads near campus; empty state or sample posts.
- Create post: short message (≤200 chars) → appears at top.
- Vote: up/down; score updates, hide threshold at -5.
- Open post → add reply; reply count increments.
- Long-press → Flag; confirm “thank you for reporting”.
- Switch sort: Hot → New → Top; show reordering.

Fallback (no emulator): use curl to create/read

```bash
# Create Post (uses seeded device id)
curl -X POST http://localhost:5000/api/post \
  -H 'Authorization: Bearer demo-device-001' \
  -H 'Content-Type: application/json' \
  -d '{"content":"Hello from SLC!","latitude":43.4723,"longitude":-80.5449}'

# Get Feed (Hot)
curl -H 'Authorization: Bearer demo-device-001' \
  'http://localhost:5000/api/posts?lat=43.4723&lon=-80.5449&sort=hot'
```

---

## Velocity & Delivery

From retrospectives (`docs/sprint_retrospectives.md`):

| Sprint | Dates | Planned | Actual | Velocity |
|---|---|---:|---:|---:|
| 1 | Nov 4–10 | 15 | 0 | 0 |
| 2 | Nov 11–18 | 33 | 30 | 30 |
| 3 | Nov 19–25 | 40 | 7 | 7 |
| 4 | Nov 26–Dec 2 | 20–25 (target) | In review | TBC |

- Average observed velocity (completed): ~12/week across Sprints 1–3.
- Scope control: prioritized P0/P1 to ensure MVP demo readiness.

---

## Quality & Testing

- Backend (pytest) — summary (see `docs/test_reports/python/`):
  - Coverage: ~80%
  - Tests: 21 passed, 0 failed
  - Notable suites: verification, posts (geofence + validation), replies, voting, flagging, rate limits (429 + Retry-After)
- Android
  - Unit/UI tests implemented for core flows; Gradle tasks:

```bash
cd CampusYap
./gradlew test
./gradlew connectedAndroidTest   # requires emulator/device
```

- Open reports quickly:

```bash
xdg-open CampusYap/docs/test_reports/python/pytest_report.html
xdg-open CampusYap/docs/test_reports/python/htmlcov/index.html
```

---

## Stakeholder Feedback (to date)

- Clear need to keep anonymity and location privacy strong — we round coordinates and avoid any email↔post linkage.
- Demo focus requested on: core feed performance, post/reply UX clarity, and moderation behavior (auto-hide and flags).
- Team retrospectives:
  - Sprint 2: “We have something to demo” — endpoints and app foundation unblocked.
  - Sprint 3: “Feed works” — validated end-to-end fetch and display, continued story completion in progress.

---

## Risks & Decisions

- Risks
  - Emulator/device flakiness during live demo — mitigated with curl fallback.
  - Location permission denied — show error UX; keep a pre-verified device on backend.
  - Load spikes — rate limiting in place; Haversine and indexes tuned for dev dataset.
- Decisions
  - MVP excludes media uploads and push notifications; focus on text-only posts.
  - Keep SQLite for dev; schema and indexes ready for migration to hosted DB.

---

## Next Steps

- Post-MVP backlog: media attachments, push notifications, admin dashboard, trending topics, DM (see `docs/user_stories.md`).
- UX polish: dark mode, transitions, accessibility checks.
- Deployment hardening: containerize backend, staging DB, logging/metrics.

---

## Appendix — Handy Commands & Links

- Backend

```bash
cd CampusYap-Backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

- Seed verified device for demos

```bash
python - <<'PY'
from hashlib import sha256
from datetime import datetime, timedelta, timezone
from src.app import create_app
from src.models import db, Verification
app = create_app()
with app.app_context():
    device = 'demo-device-001'
    v = Verification(
        device_id=sha256(device.encode()).hexdigest(),
        email='demo@uwaterloo.ca', verified=True,
        expires_at=datetime.now(timezone.utc)+timedelta(days=1)
    )
    db.session.merge(v); db.session.commit(); print('Seeded:', device)
PY
```

- Android

```bash
cd CampusYap
./gradlew assembleDebug installDebug
```

- Docs
  - API: `CampusYap/docs/api.md`
  - Domain Model: `CampusYap/docs/domain_model.md`
  - Use Cases: `CampusYap/docs/use_cases.md`
  - Test Report: `CampusYap/docs/test_report.md`

- Export to PDF (optional, local):

```bash
# Requires pandoc
cd CampusYap/docs
pandoc -t beamer -V theme:metropolis -o review_presentation.pdf review_presentation.md
```

---

## Speaker Notes (cheat sheet)

- Open with the problem statement and why anonymity/location matter.
- Emphasize privacy-by-design choices and moderation safeguards.
- Keep demo crisp: health → feed → post → vote → reply → flag → sorting.
- If anything flakes, pivot to curl outputs already visible in terminal.
- Close with velocity honesty and path to GA: polish, deploy, backlog.
