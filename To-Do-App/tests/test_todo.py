import pytest
from datetime import date, timedelta
from src.todo import connect_db, create_table, today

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
