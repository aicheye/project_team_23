
# To-Do-App Test Report


Report Date: 2025-11-24 (execution)

**Summary**
- **Project**: To-Do-App
- **Scope**: Functional verification of CRUD operations, form validation, UI rendering for templates in `To-Do-App/src`.
- **Test type**: Manual functional tests and unit test execution attempt (automated unit tests under `To-Do-App/tests`).

**Environment (attempt)**
- OS: Linux (workspace)
- Python: system Python used by test runner (not set explicitly)
- Browser(s): N/A for automated run


**Test Summary (Execution Status)**
- Automated unit tests executed: 20
- Passed: 19
- Failed: 1
- Blocked/Skipped: 0

Notes: The suite was executed in the project's venv and used the `.env` you created. I installed the `cryptography` package required by `pymysql` for authentication prior to running the tests.

**Execution Notes / Failure Log**
- I attempted to run the unit tests included in `To-Do-App/tests/test_todo.py` from the workspace, but the test run was blocked during test setup because the application requires a live MySQL database connection and environment variables for authentication.
- The application code (`src/todo.py`) raises a RuntimeError when `TODO_DB_USER` and `TODO_DB_PASSWORD` are not set. The test fixtures call `create_table()` and `connect_db()` during setup, which triggers the runtime error and prevents test discovery/execution.

Observed blocking message (root cause):
- "Set TODO_DB_USER and TODO_DB_PASSWORD environment variables." (raised by `connect_db()` in `src/todo.py`)

Because the test suite expects an accessible MySQL server (default host `riku.shoshin.uwaterloo.ca` or as set by `TODO_DB_HOST`) and valid credentials, the automated tests could not be executed in this environment without providing those credentials and a reachable DB instance.

**Detailed Test Results**


**Unit Test Results (summary)**

| Test File | Executed | Passed | Failed |
|---|---:|---:|---:|
| `tests/test_todo.py` | 20 | 19 | 1 |

**Failing Test(s)**

1) `tests/test_todo.py::test_add_valid_task`
- Observed: HTTP 302 (redirect) returned for `POST /tasks` with form data.
- Expected (test): HTTP 200 and a JSON body containing `task_id`.
- Root cause: The application `src/todo.py` intentionally redirects to the index page for `application/x-www-form-urlencoded` submissions (server-side form flow), returning HTTP 302. The test expects an API-style 200 + JSON response for the same request type.
- Recommendation: Choose consistent behavior:
	- If the UI form should redirect, update the test to expect a 302 and validate the redirect target; or
	- If API callers should receive JSON/200, modify `src/todo.py` to return JSON for form posts as well (or add separate API endpoints for JSON vs form clients).

**Execution Notes / Artifacts**
- I installed `cryptography` in the project's venv to satisfy `pymysql` authentication requirements.
- Command run (in workspace):

```bash
/home/aicheye/Code/project_team_23/.venv/bin/python -m pytest -q /home/aicheye/Code/project_team_23/To-Do-App/tests/test_todo.py
```

Sample output summary:

```
1 failed, 19 passed in 1.21s
```


**Defects Summary**
- Total defects confirmed by tests: 1
- Defect: Form POST `/tasks` returns HTTP 302 while unit test expects 200 + JSON. Severity: P1. Suggested remediation: align application behavior with test expectations or update tests.


**Risks and Issues**
- Blocking issue: Tests require a reachable MySQL instance and valid `TODO_DB_USER`/`TODO_DB_PASSWORD`. Without a test database the suite cannot be executed.

**Reproduction / How to run tests locally**
1. Ensure you have a MySQL server available and reachable from your environment. You can run a local Docker MySQL instance for testing:

```bash
# start a local MySQL container (example)
docker run --name todo-test-db -e MYSQL_ROOT_PASSWORD=rootpw -e MYSQL_DATABASE=SE101_Team_23 -e MYSQL_USER=todo_user -e MYSQL_PASSWORD=todo_pass -p 3306:3306 -d mysql:8
```

2. Export required environment variables (adjust values to your DB):

```bash
export TODO_DB_HOST=127.0.0.1
export TODO_DB_USER=todo_user
export TODO_DB_PASSWORD=todo_pass
export TODO_DB_NAME=SE101_Team_23
export TODO_TABLE_NAME=test_tasks   # tests use `test_tasks` table name
```

3. Create and activate a virtual environment, install dependencies if any:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r To-Do-App/requirements.txt  # if present
pip install pytest pymysql python-dotenv flask
```

4. Run the tests from the project root (or `To-Do-App` dir):

```bash
cd To-Do-App
pytest -q
```

Notes:
- The test file creates a `test_tasks` table during setup; ensure the `TODO_DB_USER` has permissions to create tables.
- If you prefer not to use a real DB, mock `src.todo.connect_db` in unit tests or refactor the DB layer to allow an in-memory or SQLite alternative for testing.

**Recommendations**
- Short term: Run the test suite locally after starting a local MySQL instance (Docker recommended) and setting environment variables above.
- Medium term: Refactor the data access layer to allow dependency injection so tests can use an in-memory DB or mocked connection. This will make unit tests runnable in CI without a real DB.
- Add CI job that uses a test MySQL service or spins up a Docker MySQL container before running tests.

**Conclusion / Next Steps**
- I could not execute the tests in this environment due to missing DB credentials and DB access. If you provide connection details for a test DB or allow me to run a Docker MySQL instance in the environment, I can re-run the tests and update this report with pass/fail counts and captured logs.

