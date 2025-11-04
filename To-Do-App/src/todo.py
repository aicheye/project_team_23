import os
from datetime import datetime
from typing import Any, Dict

import pymysql
from dotenv import load_dotenv
from flask import Flask, render_template, request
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

        # Get request data
        data = None
        if (request.is_json):
            data = request.get_json()
        elif (request.content_type == 'application/x-www-form-urlencoded'):
            data = request.form.to_dict()
        if not data:
            return {"error": "No update data provided"}, 400
        
        # Verify task exists and belongs to user
        cursor.execute(f"SELECT userid FROM {get_table_name()} WHERE id = %s;", id)
        task = cursor.fetchone()
        if task is None:
            cursor.close()
            conn.close()
            return {"error": "Task not found"}, 404

        # cursor.fetchone() may return a dict (DictCursor) or a tuple/row.
        if isinstance(task, dict):
            task_userid = task.get("userid")
        else:
            # assume first column is userid when not using DictCursor
            task_userid = task[0] if len(task) > 0 else None

        if task_userid != get_db_config()["user"]:
            cursor.close()
            conn.close()
            return {"error": "Unauthorized"}, 403

        # Build update query dynamically
        update_parts = []
        string_fields = ['title', 'notes', 'status']

        for field in string_fields:
            if field in data:
                update_parts.append(f"{field} = '{data[field]}'")
        
        if 'priority' in data:
            try:
                priority = int(data['priority'])
                update_parts.append(f"priority = {priority}")
            except ValueError:
                return {"error": "Priority must be an integer"}, 400
        
        if 'due_date' in data:
            try:
                update_parts.append(f"due_date = '{datetime.strptime(data['due_date'], '%Y-%m-%d').date()}'")
            except ValueError:
                return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400
        
        if not update_parts:
            return {"error": "No valid fields to update"}, 400
        
        print ("Update parts:", update_parts)

        query = f"""UPDATE {get_table_name()}
SET {", ".join(update_parts)} 
WHERE id = {id} AND userid = '{get_db_config()["user"]}';"""
        
        print(query)

        cursor.execute(query)
        conn.commit()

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

        cursor.execute(f"SELECT userid FROM {get_table_name()} WHERE id = %s;", (id,))

        task = cursor.fetchone()

        if task is None:
            cursor.close()
            conn.close()
            return {"error": "Task not found"}, 404
        if task.get("userid") != get_db_config()["user"]:
            cursor.close()
            conn.close()
            return {"error": "Unauthorized"}, 403

        delete_sql = f"DELETE FROM {get_table_name()} WHERE id = {id} and userid = '{get_db_config()['user']}';"

        cursor.execute(delete_sql)
        conn.commit()

        cursor.close()
        conn.close()

        return {"message": "Task deleted successfully"}, 200

    except Exception as e:
        return {"error": f"Error deleting task: {e}"}, 500



@app.route("/tasks/next", methods=["GET"])
def next() -> ResponseReturnValue:
    """
    Return the next actionable task for the current user.
    Highest priority incomplete task with the nearest due date.
    If no due date, use created_at timestamp.
    """
    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("SELECT USER()")
        userid_row = cursor.fetchone()
        userid = userid_row["USER()"] if userid_row else None

        if not userid:
            # Note: This returns a 500 error in Flask, which matches your test failures' root cause.
            raise RuntimeError("Could not determine current DB user.")
        
        query = """
            SELECT * FROM tasks
            WHERE userid = %s
                AND (status IS NULL OR status NOT IN ('done', 'cancelled'))
            ORDER BY
                -- 1. Prioritize tasks with lower/higher 'priority' (assuming 1 is highest priority)
                priority ASC, 
                -- 2. Prioritize tasks with an actual 'due_date'
                CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
                -- 3. Sort by the nearest 'due_date'
                due_date ASC,
                -- 4. As a tie-breaker, sort by 'created_at' (older is "next")
                created_at ASC
            LIMIT 1;
        """
        # Sentences should be split to keep them short.
        # The query uses a placeholder for security.
        cursor.execute(query, (userid,))
        task = cursor.fetchone()
        cursor.close()
        conn.close()

        if not task:
            return {"message": "No actionable tasks found."}, 404
        
        # Return the found task and a 200 status code.
        return task, 200

    except Exception as e:
        return {"Error": str(e)}, 500

@app.route('/tasks/today')
def today():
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
