import os
import pytest
from datetime import date, timedelta
from src.todo import connect_db, create_table, today
from src.todo import app

TEST_USER = "oyi"

# -------------------------------
# Set DB environment variables globally
# -------------------------------
@pytest.fixture(scope="session", autouse=True)
def set_db_env():
    os.environ["TODO_DB_USER"] = TEST_USER
    os.environ["TODO_DB_PASSWORD"] = "db8F56hJ2dgZgFK9!b^9"
    os.environ["TODO_DB_HOST"] = "riku.shoshin.uwaterloo.ca"
    os.environ["TODO_DB_NAME"] = "SE101_Team_23"
    yield

# -------------------------------
# Flask test client
# -------------------------------
@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

# -------------------------------
# Ensure tasks table exists
# -------------------------------
@pytest.fixture(scope="module", autouse=True)
def setup_db():
    create_table()
    yield

# -------------------------------
# Clean tasks table before & after each test
# -------------------------------
@pytest.fixture(autouse=True)
def clear_tasks():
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

# -------------------------------
# Helper to insert task
# -------------------------------
def insert_task(title, due, status="pending", priority=1):
    """Insert task into DB. Optional: set priority if your schema uses it."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO tasks (userid, title, due_date, status, priority)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (TEST_USER, title, due, status, priority),
    )
    conn.commit()
    cursor.close()
    conn.close()

# -------------------------------
# Helper to call endpoint
# -------------------------------
def get_next_task(client):
    response = client.get("/tasks/next")
    return response

# -------------------------------
# Tests
# -------------------------------
def test_next_returns_highest_priority_and_due_soonest(client):
    insert_task("Task Low Priority Later", date.today() + timedelta(days=2), priority=1)
    insert_task("Task High Priority Later", date.today() + timedelta(days=2), priority=5)
    insert_task("Urgent Today", date.today(), priority=10)

    response = get_next_task(client)
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "Urgent Today"


def test_next_ignores_done_and_cancelled(client):
    insert_task("Completed Task", date.today(), status="done")
    insert_task("Cancelled Task", date.today(), status="cancelled")
    insert_task("Active Task", date.today(), status="pending")

    response = get_next_task(client)
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "Active Task"


def test_next_returns_404_when_no_tasks(client):
    # Ensure table is empty
    response = get_next_task(client)
    assert response.status_code == 404
    data = response.get_json()
    assert "No actionable tasks" in data["message"]
