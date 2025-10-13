import os
from flask import Flask, request, redirect, url_for, render_template
import pymysql
from datetime import datetime, timezone

app = Flask(__name__)

# ---------------------
# Database connection. In your Terminal/Console/Powershell, run
# export TODO_DB_USER="your_username"
# export TODO_DB_PASSWORD="your_password"
# ---------------------

def get_db_config():
    return {
        'host': os.environ.get('TODO_DB_HOST', 'riku.shoshin.uwaterloo.ca'),
        'user': os.environ.get('TODO_DB_USER'),
        'password': os.environ.get('TODO_DB_PASSWORD'),
        'database': os.environ.get('TODO_DB_NAME', 'SE101_Team_23'),
        'cursorclass': pymysql.cursors.DictCursor
    }

def connect_db():
    cfg = get_db_config()
    if not cfg['user'] or not cfg['password']:
        raise RuntimeError("Set TODO_DB_USER and TODO_DB_PASSWORD environment variables.")
    return pymysql.connect(**cfg)

def create_table():
    """Create the tasks table if it doesn't already exist."""
    conn = connect_db()
    cursor = conn.cursor()

    # The syntax below works for MySQL.
    create_sql = """
    CREATE TABLE IF NOT EXISTS tasks (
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

# ---------------------
# Routes (this is where we will implement our functions)
# ---------------------

@app.route('/tasks')
def index():
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY id DESC;")
        tasks = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('index.html', tasks=tasks)
    except Exception as e:
        return f"Error loading tasks: {e}"
    

@app.route('/tasks/add', methods=['POST'])
def add():
    """
    TODO: Implement add() function.
    Create a new task record. Required fields: title, due_date (optional), notes (optional), userid. Returns the created task id or object.
    """
    pass

@app.route('/tasks/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    """
    TODO: Implement update(task_id, fields) function.
    Update fields on an existing task (title, due_date, notes, status, userid if needed). Return success/failure.
    """
    pass

@app.route('/tasks/delete/<int:id>')
def delete(id):
    """
    TODO: Implement delete(task_id) function.
    Remove a task from the database. Return success/failure.
    """
    pass

@app.route('/tasks/next')
def next():
    """
    TODO: Implement next_task().
    Return the next actionable task for the current user.
    """
    pass


@app.route('/tasks/today')
def today():
    """
    TODO: Implement today_tasks().
    Return all tasks due today for the current user.
    """
    pass


@app.route('/tasks/tomorrow')
def tomorrow():
    """
    TODO: Implement tomorrow_tasks().
    Return all tasks due tomorrow for the current user.
    """
    pass

# ---------------------
# Run app
# ---------------------

if __name__ == '__main__':
    create_table()
    app.run(debug=True)"""Server-side helpers for To-Do-App.

Configuration:
- The module reads database connection information from environment variables:
  - TODO_DB_HOST (default: riku.shoshin.uwaterloo.ca)
  - TODO_DB_USER (required)
  - TODO_DB_PASSWORD (required)
  - TODO_DB_NAME (default: SE101_Team_23)

Dependencies:
- pymysql (install with `pip install pymysql`)
"""

import os
from datetime import datetime, timezone
from typing import Optional, Dict, Any

import pymysql
from pymysql.connections import Connection


def _get_db_config() -> Dict[str, Any]:
    """Read DB connection settings from environment and return a config dict.

    Return:
        The configuration -> Dict[str, Any]
    """
    return {
        'host': os.environ.get('TODO_DB_HOST', 'riku.shoshin.uwaterloo.ca'),
        'user': os.environ.get('TODO_DB_USER'),
        'password': os.environ.get('TODO_DB_PASSWORD'),
        'database': os.environ.get('TODO_DB_NAME', 'SE101_Team_23')
    }


def _connect_database() -> Connection:
    """Connect to the MySQL database

    Returns:
    - A pymysql Connection object if successful.
    """
    db_config = _get_db_config()
    if not db_config.get('user'):
        raise RuntimeError('Database user not configured. Set TODO_DB_USER env var.')
    if not db_config.get('password'):
        raise RuntimeError('Database password not configured. Set TODO_DB_PASSWORD env var.')

    try:
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor()
        userid = _current_db_user(cursor)
        if not userid:
            raise RuntimeError('Unable to determine DB userid via USER()')

        cursor.close()

        return conn

    except pymysql.err.Error as err:
        raise RuntimeError(f'Database error: {err}')


def _current_db_user(cursor) -> str:
    """Return the current MySQL user as a string by querying USER().
    This value will be used as the `userid` field per project requirements.

    Parameters:
    - cursor: a pymysql cursor object

    Returns:
    - The current database user as a string, or empty string if not found.
    """
    cursor.execute('SELECT USER()')
    row = cursor.fetchone()
    # USER() returns 'user@host' — we keep the full string to match the DB user
    return row[0] if row else ''


def add(title: str,
        description: Optional[str] = None,
        due_date: Optional[str] = None,
        status: str = 'pending') -> int:
    """Insert a new task into the tasks table and return its id.

    Parameters:
    - title: required non-empty string
    - description: optional string
    - due_date: optional date string in YYYY-MM-DD format or None
    - status: string status, default 'pending'

    Returns:
    - The integer id of the newly inserted task.

    Raises:
    - ValueError for invalid input.
    """

    # Validate inputs
    if not title or not title.strip():
        raise ValueError('title is required and must be non-empty')

    parsed_due = None
    if due_date:
        try:
            # Accept YYYY-MM-DD strings
            parsed_due = datetime.strptime(due_date, '%Y-%m-%d').date()
        except ValueError:
            raise ValueError('due_date must be YYYY-MM-DD')

    insert_sql = (
        "INSERT INTO tasks (userid, title, description, due_date, status, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s)"
    )

    conn = None
    cursor = None
    try:
        conn = _connect_database()
        cursor = conn.cursor()

        # Timestamps in ISO format
        now = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

        params = (
            _current_db_user(cursor),
            title.strip(),
            description if description else None,
            parsed_due if parsed_due else None,
            status,
            now,
            now,
        )

        cursor.execute(insert_sql, params)
        conn.commit()

        # Get the last inserted id in a safe manner
        inserted_id = cursor.lastrowid
        return int(inserted_id)
    except pymysql.err.IntegrityError as e:
        raise RuntimeError(f'Database integrity error: {e}')
    except pymysql.err.Error as err:
        raise RuntimeError(f'Database error: {err}')
    finally:
        cursor.close()
        conn.close()


if __name__ == '__main__':
    # Example usage
    try:
        new_task_id = add(
            title='Finish project',
            description='Complete the To-Do-App project by the deadline.',
            due_date='2024-06-30',
            status='in-progress'
        )
        print(f'New task added with id: {new_task_id}')
    except Exception as e:
        print(f'Error: {e}')
