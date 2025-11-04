import pytest
from src.todo import app, create_table, connect_db
from datetime import date, timedelta

@pytest.fixture(scope="module")
def client():
    """Setup and teardown Flask test client."""
    create_table()
    app.testing = True
    client = app.test_client()

    # Ensure clean DB before testing
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks;")
    conn.commit()
    cursor.close()
    conn.close()
    yield client

@pytest.fixture
def setup_tomorrow_task():
    """Insert one task due tomorrow."""
    conn = connect_db()
    cursor = conn.cursor()
    tomorrow = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")
    cursor.execute(
        "INSERT INTO tasks (userid, title, due_date) VALUES (%s, %s, %s);",
        ("test_user", "Tomorrow Task", tomorrow)
    )
    conn.commit()
    cursor.close()
    conn.close()
    yield
    # cleanup
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE title = 'Tomorrow Task';")
    conn.commit()
    cursor.close()
    conn.close()

def test_tomorrow_returns_tasks(client, setup_tomorrow_task):
    """Check that /tasks/tomorrow returns tasks due tomorrow."""
    response = client.get("/tasks/tomorrow")
    assert response.status_code == 200
    assert b"Tomorrow Task" in response.data

def test_tomorrow_empty_when_no_tasks(client):
    """Ensure no tasks returned when none due tomorrow."""
    # clear table again
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks;")
    conn.commit()
    cursor.close()
    conn.close()

    response = client.get("/tasks/tomorrow")
    assert response.status_code == 200
    # should render index.html with no tasks listed
    assert b"Tomorrow Task" not in response.data
