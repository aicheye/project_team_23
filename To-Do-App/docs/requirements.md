# To-Do App Functional Requirements

This document defines the functional requirements for the To-Do App.  
All changes to the To-Do list must be reflected in the connected database.  
Each task record in the database should include the following fields:

- `id` (integer, primary key)
- `userid` (string, identifies the current database user)
- `title` (string, task title)
- `description` (string, optional details)
- `due_date` (date)
- `status` (string, e.g., "pending", "completed")
- `created_at` (timestamp)
- `updated_at` (timestamp)

For now, the system assumes that the logged-in database user represents the `userid`.

---

## 1. `add()`

**Purpose:**  
Add a new task to the To-Do list.

**Input Parameters:**
- `title`: string (required)
- `description`: string (optional)
- `due_date`: date (optional)
- `status`: string (default: `"pending"`)

**Process:**
- Validate that `title` is not empty.
- Capture the current `userid` (from the database session).
- Insert a new row into the database with the provided data.
- Automatically set `created_at` and `updated_at` to the current timestamp.

**Expected Output:**
- Success message or confirmation object containing the new task’s ID.
- Error if validation fails or database insertion fails.

---

## 2. `update()`

**Purpose:**  
Modify the details of an existing task.

**Input Parameters:**
- `task_id`: integer (required)
- Any combination of:
  - `title`: string  
  - `description`: string  
  - `due_date`: date  
  - `status`: string  

**Process:**
- Validate that `task_id` exists and belongs to the current `userid`.
- Update the specified fields in the database.
- Automatically update `updated_at` timestamp.

**Expected Output:**
- Success message confirming update.
- Error if task does not exist, does not belong to user, or if update fails.

---

## 3. `delete()`

**Purpose:**  
Remove a task from the To-Do list.

**Input Parameters:**
- `task_id`: integer (required)

**Process:**
- Validate that the task exists and belongs to the current `userid`.
- Delete the task record from the database.

**Expected Output:**
- Success message confirming deletion.
- Error if task is not found or belongs to another user.

---

## 4. `next()`

**Purpose:**  
Retrieve the next upcoming task (based on due date).

**Input Parameters:**
- None (implicitly filters by current `userid`).

**Process:**
- Query the database for the next task where:
  - `status` is not `"completed"`, and
  - `due_date` is the soonest upcoming date (after the current date).
- Limit the result to one record.

**Expected Output:**
- JSON or dictionary with task details.
- Message stating “No upcoming tasks” if none found.

---

## 5. `today()`

**Purpose:**  
List all tasks due today for the current user.

**Input Parameters:**
- None (implicitly filters by current `userid`).

**Process:**
- Query the database for all tasks where `due_date` is today for the current user.

**Expected Output:**
- List of all tasks due today.
- Message stating “No tasks due today” if none exist.

---

## 6. `tomorrow()`

**Purpose:**  
List all tasks due tomorrow for the current user.

**Input Parameters:**
- None (implicitly filters by current `userid`).

**Process:**
- Query the database for all tasks where `due_date` is tomorrow for the current user.

**Expected Output:**
- List of all tasks due tomorrow.
- Message stating “No tasks due tomorrow” if none exist.

---

## Notes

- All database interactions must use parameterized queries to prevent SQL injection.
- Flask will later be used to expose these functions via REST API routes.
- Unit tests should validate input handling, correct database changes, and expected outputs for each function.