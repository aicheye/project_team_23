import os
from datetime import datetime, date
from typing import Any, Dict, Optional

import pymysql
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from flask.typing import ResponseReturnValue
from pymysql import cursors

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


@app.route("/")
def root():
    from flask import redirect, url_for
    return redirect(url_for("index"))

# Updated add() route to handle forms and JSON
@app.route("/tasks", methods=["POST"])
def add() -> ResponseReturnValue:
    task: Dict[str, Optional[Any]] = {"title": None, "notes": None, "due_date": None, "priority": None}

    if request.is_json:
        data = request.get_json()
    elif request.content_type == "application/x-www-form-urlencoded":
        data = request.form.to_dict()
    else:
        return {"error": "Unsupported content type"}, 415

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

    if not task["title"]:
        return {"error": "Title is required."}, 400

    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            f"INSERT INTO {get_table_name()} (userid, title, notes, due_date, priority) VALUES (%s, %s, %s, %s, %s);",
            (get_db_config()["user"], task["title"], task["notes"], task["due_date"], task["priority"])
        )
        conn.commit()
        task_id = cursor.lastrowid
        cursor.close()
        conn.close()

        if request.content_type == "application/x-www-form-urlencoded":
            from flask import redirect, url_for
            return redirect(url_for("index"))
        else:
            from flask import jsonify
            return jsonify({"task_id": task_id}), 201
    except Exception as e:
        return {"error": f"Error adding task: {e}"}, 500

# This function is purely to render the form, this is NOT the update() function
@app.route("/tasks/update/<int:id>", methods=["GET"])
def update_form(id: int) -> ResponseReturnValue:
    """
    Display the update form for a specific task.
    """
    try:
        conn = connect_db()
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT * FROM {get_table_name()} WHERE id = %s;", (id,))
        task = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if task is None:
            return {"error": "Task not found"}, 404
            
        if task.get("userid") != get_db_config()["user"]:
            return {"error": "Unauthorized"}, 403
        
        return render_template("update.html", task=task)
    except Exception as e:
        return f"Error loading task: {e}", 500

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
        if request.is_json:
            data = request.get_json()
        elif request.content_type == "application/x-www-form-urlencoded":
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
        string_fields = ["title", "notes", "status"]

        for field in string_fields:
            if field in data:
                update_parts.append(f"{field} = '{data[field]}'")

        if "priority" in data:
            try:
                priority = int(data["priority"])
                update_parts.append(f"priority = {priority}")
            except ValueError:
                return {"error": "Priority must be an integer"}, 400

        if "due_date" in data:
            try:
                update_parts.append(
                    f"due_date = '{datetime.strptime(data['due_date'], '%Y-%m-%d').date()}'"
                )
            except ValueError:
                return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

        if not update_parts:
            return {"error": "No valid fields to update"}, 400

        print("Update parts:", update_parts)

        query = f"""UPDATE {get_table_name()}
SET {", ".join(update_parts)} 
WHERE id = {id} AND userid = '{get_db_config()["user"]}';"""

        print(query)

        cursor.execute(query)
        conn.commit()

        cursor.close()
        conn.close()

        # Redirect to index if form submission, return JSON if API call
        if request.content_type == "application/x-www-form-urlencoded":
            from flask import redirect, url_for
            return redirect(url_for("index"))
        else:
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
def next_task():
    """
    Return the next actionable task for the current user:
    - Highest priority incomplete task with nearest due date.
    - If no due date, use created_at timestamp.
    """
    try:
        conn = connect_db()
        cursor = conn.cursor()

        # Get current user for tests (or from MySQL USER())
        userid = os.environ.get("TODO_DB_USER")
        if not userid:
            cursor.execute("SELECT USER()")
            userid_row = cursor.fetchone()
            userid = userid_row["USER()"] if userid_row else None

        if not userid:
            raise RuntimeError("Could not determine current DB user.")

        # Use table name from environment (test vs production)
        table_name = os.environ.get("TODO_TABLE_NAME", "tasks")
        print("DEBUG: Using table =", table_name)
        print("DEBUG: Using userid =", userid)

        # Correct SQL, no trailing comma in ORDER BY
        query = f"""
        SELECT * FROM {table_name}
        WHERE userid = %s
          AND (status IS NULL OR status NOT IN ('done', 'cancelled'))
        ORDER BY
            priority ASC,
            CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
            due_date ASC,
            created_at ASC
        LIMIT 1;
        """

        cursor.execute(query, (userid,))
        task = cursor.fetchone()
        cursor.close()
        conn.close()

        if not task:
            return jsonify({"message": "No actionable tasks found."}), 404

        # Format dates for JSON responses
        if task.get("due_date") and isinstance(task["due_date"], (datetime, date)):
            task["due_date"] = task["due_date"].strftime("%Y-%m-%d")
        if task.get("created_at") and isinstance(task["created_at"], (datetime, date)):
            task["created_at"] = task["created_at"].strftime("%Y-%m-%d %H:%M:%S")

        return jsonify(task), 200

    except Exception as e:
        print("DEBUG /tasks/next error:", e)
        return jsonify({"Error": str(e)}), 500

@app.route('/tasks/today')
def today():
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
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM tasks WHERE due_date = CURDATE() + INTERVAL 1 DAY;"
        )
        tasks = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template("index.html", tasks=tasks)
    except Exception as e:
        return f"Error loading tasks: {e}", 500


# ---------------------
# Run app
# ---------------------

if __name__ == "__main__":
    create_table()
    app.run(debug=True)