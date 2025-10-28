<<<<<<< HEAD

# To-Do-App Project Charter

## 1. Project Overview

Project name: To-Do-App (local-first web-accessible prototype)

Purpose: Deliver a small, robust To-Do list application that stores tasks in a database and exposes a local web interface using Flask. This project will implement core task-management functions (add, update, delete, next, today, tomorrow) and a user-aware task model so the app can later be extended to multi-user, web-deployed scenarios.

Scope: Implement a functional CLI-backed and Flask-accessible To-Do application with a persistent database. Provide tests for each core function and a test plan. Follow the repository workflow requirements in the project README (issue, branch, subbranches for each function/test, pull requests and reviews).

Out of scope: Full production deployment, advanced authentication, mobile apps, and integrations beyond the local web server prototype.

## 2. Objectives and Success Criteria

- Implement core task operations with persistent storage: add(), update(), delete(), next(), today(), tomorrow().
- Store tasks with a userid field so queries can be scoped to the current DB user.
- Provide a simple Flask web interface for viewing and modifying tasks locally.
- Create unit tests for each function and a test plan with test cases covering happy paths and edge cases.
- Follow the branching and code-review process described in `README.md`.

Success criteria:
- All core functions implemented and covered by automated tests (unit tests pass).
- A local Flask server can be started to interact with the To-Do list.
- Clear documentation (README, charter, requirements, test plan) present in the repo.

## 3. Stakeholders and Roles

- Product owner / instructor: d3feng (approver of final merge request)
- Team members: (assign individual members to functions and tests in your team workflow)
	- Sean
        - Implements: add(), tommorow()
        - Tests: update()
        - Reviews: delete()
	- Matthew
        - Implements: update()
        - Tests: delete()
        - Reviews: next()
	- Olivia
        - Implements: delete()
        - Tests: next()
        - Reviews: today()
	- Qinkai
        - Implements: next()
        - Tests: today()
        - Reviews: add(), tommorow()
	- Gabriel
        - Implements: today()
        - Tests: add(), tommorow()
        - Reviews: update()

## 4. Key Features and Functional Requirements

Primary functions (must persist changes to the database and be testable):

- add(task): Create a new task record. Required fields: title, due_date (optional), notes (optional), userid. Returns the created task id or object.

- update(task_id, fields): Update fields on an existing task (title, due_date, notes, status, userid if needed). Return success/failure.

- delete(task_id): Remove a task from the database. Return success/failure.

- next(): Return the next actionable task for the current user. Definition: the highest priority incomplete task with the nearest due date; if no due date, use created timestamp.

- today(): Return all tasks due today for the current user.

- tomorrow(): Return all tasks due tomorrow for the current user.

Additional requirements:

- All functions must scope queries by userid so multiple users' data can coexist in the same DB (initial security model: rely on the DB login user).
- Provide clear, consistent error handling (invalid IDs, DB errors, invalid params).

## 5. Data Model

Minimal Task table schema (SQL-like):

CREATE TABLE tasks (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	userid TEXT NOT NULL,
	title TEXT NOT NULL,
	notes TEXT,
	due_date DATE, -- optional, stored as ISO date (YYYY-MM-DD)
	status TEXT DEFAULT 'pending', -- e.g., pending, done, cancelled
	priority INTEGER DEFAULT 0,
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

Notes:
- The `userid` column allows the later addition of per-user task views.
- Use parameterized queries to prevent SQL injection.

## 6. Web Strategy (Flask)

- Framework: Flask (local-only prototype). Install with `pip install flask`.
- Endpoints (examples):
	- GET /tasks - list tasks for current userid
	- POST /tasks - add a task
    - POST /tasks/update/<id> - update a task
    - POST /tasks/delete/<id> - delete a task
	- GET /tasks/next - get next task
	- GET /tasks/today - tasks due today
	- GET /tasks/tomorrow - tasks due tomorrow

- Authentication: For now, rely on the DB login userid; later add session-based login or OAuth.
- UI: Minimal HTML templates for listing and editing tasks; primary focus on API endpoints for testability.

## 7. Testing and Test Plan

Testing approach:

- Unit tests: For each function add/update/delete/next/today/tomorrow, write unit tests that exercise happy path and error paths (invalid ids, empty inputs, DB errors). Use the `tests/` folder and the existing `test_code.py` pattern.

- Integration tests: Start the Flask app against a test database (temporary SQLite file or in-memory DB) and call endpoints to verify persistence and API behavior.

- Test cases (example):
	- add(): create a task with title only; assert task saved and returned id.
	- update(): change title and due_date; assert fields updated and updated_at changed.
	- delete(): delete existing task; assert it no longer exists.
	- next(): create multiple tasks with priorities/due dates; assert correct task returned.
	- today()/tomorrow(): create tasks with due dates and check returned lists match.
	- permission scoping: ensure tasks returned are only for the current userid.

Test environment:
- Use pytest (or existing test harness in repo). Tests should use a temporary SQLite DB (file or :memory:) and seed data for deterministic results.

## 8. Development Workflow and Branching

- Create a top-level issue for the To-Do-App feature.
- Create a feature branch e.g., `feature/todo-app` from which all subbranches are created.
- For each core function or test, create a subbranch, e.g., `feature/todo-add`, `feature/todo-add-tests`.
- Each function developer implements the function in their subbranch and creates a merge request into `feature/todo-app`.
- A separate team member writes and pushes tests in their subbranch and opens a merge request into `feature/todo-app`.
- A reviewer inspects merge requests and approves or requests changes. If not approved, dev and tester iterate until approval.
- When all functions/tests are merged into `feature/todo-app`, create a final Merge Request targeting the main branch and assign to `d3feng` for approval.

Code standards:

- Use clear docstrings and function-level comments.
- Prefer parameterized SQL queries or an ORM (e.g., SQLAlchemy) to avoid SQL injection.
- Add unit tests and keep test coverage for core functions.

## 9. Acceptance Criteria

- All required functions implemented and covered by passing unit tests.
- Flask server runs locally and exposes the documented endpoints.
- Documentation (this charter, requirements, test plan) present in `To-Do-App/docs/`.
- Merge Request submitted and assigned to `d3feng` for final approval.

## Appendix: Developer Notes

- Use ISO date strings (YYYY-MM-DD) for due_date to simplify parsing.
- For the `next()` function, clearly document tie-breakers (priority > earliest due date > created_at).
- Keep the web UI minimal; prioritize API-first design so tests can drive behavior.
=======
>>>>>>> 207789f159e20736610d259864e56478bbcfac84
