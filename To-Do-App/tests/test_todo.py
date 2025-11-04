import os
from datetime import date, timedelta

import pytest
from dotenv import load_dotenv
from src.todo import app, connect_db, create_table  # adjust path if needed


@pytest.fixture(scope="module")
def client():
    """Setup and teardown the Flask test client."""
    create_table()  # Ensure table exists
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def db():
    """Provide database connection for each test."""
    conn = connect_db()
    yield conn
    # Clean up test data after each test
    cursor = conn.cursor()
    cursor.execute("DELETE FROM test_tasks")
    conn.commit()
    cursor.close()
    conn.close()


@pytest.fixture
def task(db):
    """Create a sample task for testing."""
    cursor = db.cursor()
    cursor.execute(f"""
        INSERT INTO test_tasks (userid, title, notes)
        VALUES ('{os.environ["TODO_DB_USER"]}', 'Test Task', 'Test Notes')
    """)
    task_id = cursor.lastrowid
    db.commit()
    cursor.close()

    return task_id


def clear_tasks():
    """Utility: clear tasks table after each test."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks;")
    conn.commit()
    cur.close()
    conn.close()


def test_add_valid_task(client):
    """✅ Test: valid task creation."""
    clear_tasks()
    data = {
        "title": "Buy groceries",
        "notes": "Milk, eggs",
        "due_date": "2025-10-10",
        "priority": "1",
    }
    response = client.post(
        "/tasks", data=data, content_type="application/x-www-form-urlencoded"
    )
    assert response.status_code == 200
    json_data = response.get_json()
    assert "task_id" in json_data
    assert isinstance(json_data["task_id"], int)


def test_add_missing_title(client):
    """❌ Test: missing title should return error."""
    clear_tasks()
    data = {"notes": "Forgot title", "due_date": "2025-10-10"}
    response = client.post(
        "/tasks", data=data, content_type="application/x-www-form-urlencoded"
    )
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_add_invalid_date_format(client):
    """❌ Test: invalid date format should return error."""
    clear_tasks()
    data = {"title": "Bad Date", "due_date": "10-10-2025"}  # Wrong format
    response = client.post(
        "/tasks", data=data, content_type="application/x-www-form-urlencoded"
    )
    assert response.status_code == 400
    assert "Invalid date format" in response.get_json()["error"]


@pytest.fixture(scope="session", autouse=True)
def setup_test_table():
    """Create and setup test table before all tests."""
    os.environ["TODO_TABLE_NAME"] = "test_tasks"  # Use test table during tests
    load_dotenv()
    conn = connect_db()
    cursor = conn.cursor()

    # Create test table
    create_sql = """
    CREATE TABLE IF NOT EXISTS test_tasks (
        id INT AUTO_INCREMENT PRIMARY KEY,
        userid VARCHAR(255) NOT NULL,
        title VARCHAR(255) NOT NULL,
        notes TEXT,
        due_date DATE,
        status VARCHAR(50) DEFAULT 'pending',
        priority INT DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    );
    """
    cursor.execute(create_sql)
    conn.commit()
    cursor.close()
    conn.close()


def test_successful_delete(client, db, task):
    """Test successful deletion of a task"""
    response = client.post(f"/tasks/delete/{task}")

    assert response.status_code == 200
    assert response.json == {"message": "Task deleted successfully"}

    # Verify task is actually deleted
    cursor = db.cursor()
    cursor.execute("SELECT * FROM test_tasks WHERE id = %s", (task,))
    assert cursor.fetchone() is None
    cursor.close()


def test_delete_nonexistent_task(client):
    """Test deletion of a non-existent task"""
    response = client.post("/tasks/delete/999")

    assert response.status_code == 404
    assert response.json == {"error": "Task not found"}


def test_delete_no_authorization(client, db):
    """Test deletion without proper authorization"""
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO test_tasks (userid, title, notes)
        VALUES ('INVALID_USER', 'Test Task', 'Test Notes')
    """)
    task_id = cursor.lastrowid
    cursor.execute(f"SELECT * FROM test_tasks WHERE id = {task_id}")
    print(cursor.fetchone())
    db.commit()
    cursor.close()

    response = client.post(f"/tasks/delete/{task_id}")

    assert response.status_code == 403
    assert response.json == {"error": "Unauthorized"}


def test_update_ok(client, db, task):
    """Test successful update of a task"""
    update_data = {
        "title": "Updated Task",
        "notes": "Updated Notes",
        "due_date": "2024-12-31",
        "status": "completed",
        "priority": 2,
    }
    response = client.post(f"/tasks/update/{task}", json=update_data)

    assert response.status_code == 200
    assert response.json["message"] == f"Task {task} updated successfully"

    # Verify task is actually updated
    cursor = db.cursor()
    cursor.execute("SELECT * FROM test_tasks WHERE id = %s", (task,))
    updated_task = cursor.fetchone()

    print(updated_task)

    assert updated_task["title"] == "Updated Task"
    assert updated_task["notes"] == "Updated Notes"
    assert str(updated_task["due_date"]) == "2024-12-31"
    assert updated_task["status"] == "completed"
    assert updated_task["priority"] == 2
    assert updated_task["userid"] == os.environ["TODO_DB_USER"]
    cursor.close()


def test_update_invalid_date(client, task):
    """Test update with invalid date format"""
    update_data = {
        "due_date": "31-12-2024"  # Invalid format
    }
    response = client.post(f"/tasks/update/{task}", json=update_data)

    assert response.status_code == 400
    assert response.json == {"error": "Invalid date format. Use YYYY-MM-DD."}


def test_update_invalid_priority(client, task):
    """Test update with non-integer priority"""
    update_data = {
        "priority": "high"  # Invalid priority
    }
    response = client.post(f"/tasks/update/{task}", json=update_data)

    assert response.status_code == 400
    assert response.json == {"error": "Priority must be an integer"}


def test_update_no_fields(client, task):
    """Test update with no valid fields"""
    update_data = {"invalid_field": "value"}
    response = client.post(f"/tasks/update/{task}", json=update_data)

    assert response.status_code == 400
    assert response.json == {"error": "No valid fields to update"}


def test_update_unauthorized(client, db):
    """Test update without proper authorization"""
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO test_tasks (userid, title, notes)
        VALUES ('INVALID_USER', 'Test Task', 'Test Notes')
    """)
    task_id = cursor.lastrowid
    db.commit()
    cursor.close()

    update_data = {"title": "Updated Task"}
    response = client.post(f"/tasks/update/{task_id}", json=update_data)

    assert response.status_code == 403
    assert response.json == {"error": "Unauthorized"}


def test_update_nonexistent_task(client):
    """Test update of a non-existent task"""
    update_data = {"title": "Updated Task"}
    response = client.post("/tasks/update/999", json=update_data)

    assert response.status_code == 404
    assert response.json == {"error": "Task not found"}


@pytest.fixture
def setup_tomorrow_task():
    """Insert one task due tomorrow."""
    conn = connect_db()
    cursor = conn.cursor()
    tomorrow = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")
    cursor.execute(
        "INSERT INTO tasks (userid, title, due_date) VALUES (%s, %s, %s);",
        ("test_user", "Tomorrow Task", tomorrow),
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
