import os

import pytest
from dotenv import load_dotenv
from src.todo import app, connect_db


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

@pytest.fixture
def client():
    """Provide a Flask test client."""
    app.config['TESTING'] = True  # Enable testing mode
    with app.test_client() as client:
        yield client

def test_successful_delete(client, db, task):
    """Test successful deletion of a task"""
    response = client.post(f'/tasks/delete/{task}')
    
    assert response.status_code == 200
    assert response.json == {"message": "Task deleted successfully"}
    
    # Verify task is actually deleted
    cursor = db.cursor()
    cursor.execute("SELECT * FROM test_tasks WHERE id = %s", (task,))
    assert cursor.fetchone() is None
    cursor.close()

def test_delete_nonexistent_task(client):
    """Test deletion of a non-existent task"""
    response = client.post('/tasks/delete/999')
    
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
