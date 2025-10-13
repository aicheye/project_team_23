import os
from datetime import datetime, timezone
from typing import Any, Dict, Final, List, Optional

import pymysql
from flask import Flask, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

DEFAULT_PRIORITY: Final[int] = 0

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


@app.route("/tasks/add/", methods=["POST"])
def add() -> ResponseReturnValue:
def add() -> ResponseReturnValue:
    """
    add() creates a new task record.
    Fields: title, notes (optional), due_date (optional), priority (optional).
    Returns: the created task id.
    """

    task: Dict[str, Optional[Any]] = {
        "title": None,
        "notes": None,
        "due_date": None,
        "priority": None,
    }

    if (
        request.method == "POST"
        and request.is_json
        and request.headers.get("Accept") == "application/json"
    ):
        data = request.get_json()
        task["title"] = data.get("title")
        task["notes"] = data.get("notes")
        due_date_str = data.get("due_date")
        if due_date_str:
            try:
                task["due_date"] = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            except ValueError:
                return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400
        priority_str = data.get("priority")
        if priority_str and priority_str.isdigit():
            task["priority"] = int(priority_str)
        else:
            task["priority"] = DEFAULT_PRIORITY

        if not task["title"]:
            return {"error": "Title is required."}, 400

        try:
            conn = connect_db()
            cursor = conn.cursor()
            insert_sql = """
            INSERT INTO tasks (userid, title, notes, due_date, priority)
             VALUES (%s, %s, %s, %s, %s);
            """
            cursor.execute(
                insert_sql,
                (
                    get_db_config()["user"],
                    task["title"],
                    task["notes"],
                    task["due_date"],
                    task["priority"],
                ),
            )
            conn.commit()
            task_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return {"task_id": task_id}, 200
        except Exception as e:
            return {"error": f"Error adding task: {e}"}, 500

    return {"error": "Invalid request method."}, 405


@app.route("/tasks/update/<int:id>", methods=["POST"])
def update(id: int) -> ResponseReturnValue:
    """
    TODO: Implement update(task_id, fields) function.
    Update fields on an existing task (title, notes, due_date, status, if required). Return success/failure.
    """
    pass


@app.route("/tasks/delete/<int:id>", methods=["POST"])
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
    pass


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
