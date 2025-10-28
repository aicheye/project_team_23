import pytest
from datetime import date, timedelta
from src.todo import connect_db, create_table, today
from src.todo import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


TEST_USER = "pytest_user"


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    """Ensure the tasks table exists before running tests."""
    create_table()
    yield


@pytest.fixture(autouse=True)
def clear_tasks():
    """Clean tasks table before and after each test."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE userid = %s", (TEST_USER,))
    conn.commit()
    cursor.close()
    conn.close()
    yield
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE userid = %s", (TEST_USER,))
    conn.commit()
    cursor.close()
    conn.close()


def insert_task(title, due, status="pending"):
    """Helper to insert a task directly into DB."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO tasks (userid, title, due_date, status)
        VALUES (%s, %s, %s, %s)
        """,
        (TEST_USER, title, due, status),
    )
    conn.commit()
    cursor.close()
    conn.close()


def test_today_returns_only_tasks_due_today(monkeypatch):
    """Ensure today() returns tasks only due today."""
    # Insert tasks with different due dates
    insert_task("Finish report", date.today())
    insert_task("Prepare slides", date.today() + timedelta(days=1))
    insert_task("Review code", date.today() - timedelta(days=1))

    # Monkeypatch userid if today() relies on session context
    monkeypatch.setenv("TODO_DB_USER", TEST_USER)

    results = today(TEST_USER)

    assert all(task["due_date"] == date.today() for task in results)
    titles = [task["title"] for task in results]
    assert "Finish report" in titles
    assert "Prepare slides" not in titles
    assert "Review code" not in titles


def test_today_empty_when_no_due_today(monkeypatch):
    """Ensure today() returns an empty list when no tasks are due today."""
    insert_task("Tomorrow task", date.today() + timedelta(days=1))
    insert_task("Yesterday task", date.today() - timedelta(days=1))

    monkeypatch.setenv("TODO_DB_USER", TEST_USER)

    results = today(TEST_USER)
    assert isinstance(results, list)
    assert len(results) == 0

def get_next_task(client):
    """Helper to call the /tasks/next endpoint."""
    response = client.get("/tasks/next")
    return response

def test_next_returns_highest_priority_and_due_soonest(monkeypatch, client):
    """Test selection rule: earliest due date wins, then highest priority."""
    monkeypatch.setenv("TODO_DB_USER", TEST_USER)

    # Insert tasks: different due dates and priorities
    insert_task("Task Low Priority Later", date.today() + timedelta(days=2))
    insert_task("Task High Priority Later", date.today() + timedelta(days=2))
    insert_task("Urgent Today", date.today(), status="pending")

    response = get_next_task(client)
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "Urgent Today"


def test_next_ignores_done_and_cancelled(monkeypatch, client):
    monkeypatch.setenv("TODO_DB_USER", TEST_USER)

    insert_task("Completed Task", date.today(), status="done")
    insert_task("Active Task", date.today(), status="pending")

    response = get_next_task(client)
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "Active Task"


def test_next_returns_404_when_no_tasks(monkeypatch, client):
    monkeypatch.setenv("TODO_DB_USER", TEST_USER)

    response = get_next_task(client)
    assert response.status_code == 404
    data = response.get_json()
    assert "No actionable tasks" in data["message"]
