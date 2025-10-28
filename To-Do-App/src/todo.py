import os
from typing import Any, Dict

import pymysql
from dotenv import load_dotenv
from flask import Flask, render_template
from flask.typing import ResponseReturnValue

app = Flask(__name__)

# ---------------------
# Database connection. In your Terminal/Console/Powershell, run
# export TODO_DB_USER="your_username"
# export TODO_DB_PASSWORD="your_password"
# ---------------------


def get_db_config() -> Dict[str, Any]:
    load_dotenv()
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

def get_table_name() -> str:
    """Get the table name based on the environment."""
    return os.environ.get("TODO_TABLE_NAME", "tasks")

# ---------------------
# Routes (this is where we will implement our functions)
# ---------------------


@app.route("/tasks", methods=["GET"])
def index() -> ResponseReturnValue:
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {get_table_name()} ORDER BY id DESC;")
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


@app.route("/tasks/update/<int:id>", methods=["POST"])
def update(id: int) -> ResponseReturnValue:
    """
    Update fields on an existing task (title, notes, due_date, status, priority).
    Only updates fields that are provided in the request.
    Returns success/failure message with appropriate status code.
    """
    try:
        conn = connect_db()
        cursor = conn.cursor()

        # Get current user
        cursor.execute("SELECT USER()")
        userid_row = cursor.fetchone()
        userid = userid_row["USER()"] if userid_row else None

        if not userid:
            raise RuntimeError("Could not determine current DB user.")

        # Get request data
        data = request.get_json()
        if not data:
            return {"error": "No update data provided"}, 400

        # Build update query dynamically
        update_parts = []
        params = []
        valid_fields = ['title', 'notes', 'due_date', 'status', 'priority']

        for field in valid_fields:
            if field in data:
                update_parts.append(f"{field} = %s")
                params.append(data[field])

        if not update_parts:
            return {"error": "No valid fields to update"}, 400

        # Add task ID and userid to params for WHERE clause
        params.extend([id, userid])

        query = f"""
            UPDATE tasks 
            SET {", ".join(update_parts)}
            WHERE id = %s AND userid = %s
        """

        cursor.execute(query, params)
        conn.commit()

        if cursor.rowcount == 0:
            return {"error": "Task not found or not authorized"}, 404

        cursor.close()
        conn.close()

        return {"message": f"Task {id} updated successfully"}, 200

    except Exception as e:
        return {"error": str(e)}, 500


@app.route("/tasks/delete/<int:id>", methods=["POST"])
def delete(id: int) -> ResponseReturnValue:
    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(f"SELECT userid FROM {get_table_name()} WHERE id = %s;", (id))

        task = cursor.fetchone()

        if (task is None):
            return {"error": "Task not found"}, 404
        
        if (task['userid'] != get_db_config()["user"]):
            return {"error": "Unauthorized"}, 403
        
        delete_sql = f"DELETE FROM {get_table_name()} WHERE id = %s and userid = %s;"
        cursor.execute(delete_sql, (id, get_db_config()["user"]))

        conn.commit()
        cursor.close()
        conn.close()

        return {"message": "Task deleted successfully"}, 200

    except Exception as e:
        return {"error": f"Error deleting task: {e}"}, 500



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
