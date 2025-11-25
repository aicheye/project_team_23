# To-Do-App Test Plan

Purpose: Define the testing approach for the To-Do-App (a simple Flask app providing CRUD for todo items and basic templates).

**Scope**
- In scope: core features of the To-Do-App in `src/todo.py` and templates in `templates/` — create, read, update, delete tasks; mark complete/incomplete; basic input validation; UI rendering for `index.html`, `update.html`.
- Out of scope: deployment automation, third-party integrations, performance/stress testing beyond lightweight manual checks.

**Objectives**
- Verify functional correctness for CRUD operations.
- Verify form validation and user-friendly error handling.
- Verify UI flows and template rendering.
- Provide reproducible test cases for manual and automated testing.

**Test Items**
- `src/todo.py` endpoints and logic
- `templates/index.html`, `templates/update.html`, `templates/master.html`
- Static files in `static/` (CSS) as they affect rendering

**Test Approach**
- Manual functional testing for all test cases described below.
- Unit tests (existing `tests/test_todo.py`) should be executed as part of CI; add or extend unit tests to cover new test-cases.
- Basic browser checks (local) for UI layout and form behavior.

**Test Types**
- Functional tests
- Input validation tests
- UI rendering checks (manual)
- Regression tests (run unit tests)

**Environment**
- OS: Linux (developer machine)
- Python: Use project's virtual environment (Python 3.10+ recommended)
- Dependencies: as used by the project (install via existing project instructions or `pip install -r requirements.txt` if present)
- Browser: Chrome/Firefox for manual UI checks

**Entry Criteria**
- Code under test is available locally in `To-Do-App/src` and templates exist in `To-Do-App/src/templates`.
- Developer has an environment with required Python version and dependencies installed.

**Exit Criteria**
- All high-priority test cases (priority P0/P1) pass OR all open defects for P0/P1 are documented with mitigations.

**Test Data**
- Use simple textual todos; examples: "Buy milk", "Write unit tests", including edge cases (empty string, very long string, strings with special characters).

**Roles & Responsibilities**
- Author: Sean Yang
- Executor: Sean Yang
- Reporter: Sean Yang

**Test Cases**

TC-001 — Create a new todo (P0)
- Objective: Verify creating a new todo from the index page.
- Steps: 1) Open the app index route. 2) Enter `Buy milk` in the create form. 3) Submit.
- Expected: New item appears in the list with correct text; persisted (reload shows item).

TC-002 — Reject empty todo (P0)
- Objective: Verify empty todo is not created.
- Steps: Submit the create form with empty input.
- Expected: Validation error displayed; no new item created.

TC-003 — Update an existing todo (P0)
- Objective: Verify update flow via the update page.
- Steps: 1) Create test item. 2) Click edit. 3) Change text to `Buy almond milk`. 4) Save.
- Expected: Item text updated and persisted.

TC-004 — Delete a todo (P0)
- Objective: Verify delete functionality.
- Steps: Create item, then click delete for that item.
- Expected: Item removed and not present after reload.

TC-005 — Mark complete / incomplete (P1)
- Objective: Verify toggling complete state.
- Steps: Create item, mark complete, verify UI indicates complete; toggle back.
- Expected: Status toggles and persists.

TC-006 — Long text handling (P2)
- Objective: Verify very long todo text behaves gracefully.
- Steps: Create an item with 1000+ characters.
- Expected: UI does not break; item saved or a clear validation message appears.

TC-007 — Special characters and XSS check (P1)
- Objective: Ensure input is sanitized or safely rendered.
- Steps: Enter `<script>alert(1)</script>` as todo text.
- Expected: Script is not executed; text appears escaped or sanitized.

TC-008 — Template rendering (P1)
- Objective: Verify `index.html`, `master.html`, and `update.html` load without server errors.
- Steps: Visit pages in browser.
- Expected: 200 response and pages render correctly.

TC-009 — Static assets load (P2)
- Objective: Ensure CSS loads and basic styling applies.
- Steps: Open `index.html` and inspect styling.
- Expected: CSS file returned and applied.

TC-010 — Unit tests run (P0)
- Objective: Execute the project's unit tests in `tests/`.
- Steps: Run `pytest -q` from project root (or project-specific test runner).
- Expected: All existing unit tests pass.

**Test Case Traceability**
- Map each test case to functional requirements in the project docs (e.g., features listed in `docs/requirements.md`).

**Schedule**
- Manual execution: 1–2 hours depending on iterations and defect fixes.

**Risks & Mitigations**
- Risk: Missing dependencies or mismatched Python version. Mitigation: Create a virtualenv and install project deps.

**Deliverables**
- `docs/test_plan.md` (this file)
- `docs/test_report.md` (to be updated after test execution)
