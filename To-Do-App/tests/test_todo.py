import pytest
from flask import Flask
from src.todo import app, create_table, connect_db  # adjust path if needed
import pymysql


@pytest.fixture(scope="module")
def client():
    """Setup and teardown the Flask test client."""
    create_table()  # Ensure table exists
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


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
    data = {"title": "Buy groceries", "notes": "Milk, eggs", "due_date": "2025-10-10", "priority": "1"}
    response = client.post("/tasks", data=data, content_type="application/x-www-form-urlencoded")
    assert response.status_code == 200
    json_data = response.get_json()
    assert "task_id" in json_data
    assert isinstance(json_data["task_id"], int)


def test_add_missing_title(client):
    """❌ Test: missing title should return error."""
    clear_tasks()
    data = {"notes": "Forgot title", "due_date": "2025-10-10"}
    response = client.post("/tasks", data=data, content_type="application/x-www-form-urlencoded")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_add_invalid_date_format(client):
    """❌ Test: invalid date format should return error."""
    clear_tasks()
    data = {"title": "Bad Date", "due_date": "10-10-2025"}  # Wrong format
    response = client.post("/tasks", data=data, content_type="application/x-www-form-urlencoded")
    assert response.status_code == 400
    assert "Invalid date format" in response.get_json()["error"]

