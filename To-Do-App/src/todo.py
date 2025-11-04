import os
from typing import Any, Dict

import pymysql
from flask import Flask, render_template
from flask.typing import ResponseReturnValue
from pymysql import cursors
from datetime import date

app = Flask(__name__)

# ---------------------
# Database connection. In your Terminal/Console/Powershell, run
# export TODO_DB_USER="your_username"
# export TODO_DB_PASSWORD="your_password"
# ---------------------


def get_db_config() -> Dict[str, Any]:
    return {
        "host": os.environ.get("TODO_DB_HOST", "riku.shoshin.uwaterloo.ca"),
        "user": os.environ.get("TODO_DB_USER"),
        "password": os.environ.get("TODO_DB_PASSWORD"),
        "database": os.environ.get("TODO_DB_NAME", "SE101_Team_23"),
        "cursorclass": pymysql.cursors.DictCursor,
    }


def connect_db() -> pymysql.connections.Connection:
    cfg = get_db_config()
    if not cfg["user"] or not cfg["password"]:
        raise RuntimeError(
            "Set TODO_DB_USER and TODO_DB_PASSWORD environment variables."
        )
    return pymysql.connect(**cfg)


def create_table() -> None:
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


@app.route("/tasks", methods=["GET"])
def index() -> ResponseReturnValue:
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY id DESC;")
        tasks = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template("index.html", tasks=tasks)
    except Exception as e:
        return f"Error loading tasks: {e}", 500


@app.route("/tasks", methods=["POST"])
def add() -> ResponseReturnValue:
    """
    TODO: Implement add() function.
    Creates a new task record with fields title, notes (optional), due_date (optional), priority (optional). Returns the created task id or object.
    """
    pass


@app.route("/tasks/<int:id>", methods=["PUT"])
def update(id: int) -> ResponseReturnValue:
    """
    TODO: Implement update(task_id, fields) function.
    Update fields on an existing task (title, notes, due_date, status, if required). Return success/failure.
    """
    pass


@app.route("/tasks/<int:id>", methods=["DELETE"])
def delete(id: int) -> ResponseReturnValue:
    """
    TODO: Implement delete(task_id) function.
    Remove a task from the database. Return success/failure.
    """
    pass


@app.route("/tasks/next", methods=["GET"])
def next() -> ResponseReturnValue:
    """
    TODO: Implement next_task().
    Return the next actionable task for the current user.
    """
    pass


@app.route("/tasks/today", methods=["GET"])
def today() -> ResponseReturnValue:
    """
    TODO: Implement today_tasks().
    Return all tasks due today for the current user.
    """
    try:
        conn = connect_db()
        cursor = conn.cursor()

        # Identify the current user (simplified assumption)
        current_user = os.environ.get("TODO_DB_USER")
        today_date = date.today()

        # Query tasks due today for that user
        query = """
            SELECT * FROM tasks
            WHERE userid = %s AND due_date = %s
            ORDER BY priority DESC, id ASC;
        """
        cursor.execute(query, (current_user, today_date))
        tasks = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template("today.html", tasks=tasks)
    except Exception as e:
        return f"Error loading today's tasks: {e}", 500


@app.route("/tasks/tomorrow", methods=["GET"])
def tomorrow() -> ResponseReturnValue:
    """
    TODO: Implement tomorrow_tasks().
    Return all tasks due tomorrow for the current user.
    """
    pass


# ---------------------
# Run app
# ---------------------

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
