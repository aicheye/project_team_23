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

@app.route('/tasks/next', methods=['GET'])
def next():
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
    app.run(debug=True)