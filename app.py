from flask import Flask, render_template, request, redirect, url_for, session
from task_manager import TaskManager
import json
import os
import hashlib

app = Flask(__name__)
app.secret_key = "tajnaklyuch123"

USERS_FILE = "users.json"


def load_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def get_user_tasks_file(username):
    return os.path.join("tasks", f"{username}.json")


@app.route("/")
def index():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    filepath = get_user_tasks_file(username)
    if not os.path.exists(filepath):
        with open(filepath, "w") as f:
            json.dump([], f)
    tm = TaskManager(filepath)
    return render_template("index.html", tasks=tm.tasks, username=username)


@app.route("/add", methods=["POST"])
def add():
    if "username" not in session:
        return redirect(url_for("login"))
    title = request.form.get("title")
    priority = request.form.get("priority", "medium")
    category = request.form.get("category", "general")
    deadline = request.form.get("deadline") or None
    if title:
        tm = TaskManager(get_user_tasks_file(session["username"]))
        new_id = max((t.id for t in tm.tasks), default=0) + 1
        from task import Task
        task = Task(new_id, title, priority, category, deadline)
        tm.tasks.append(task)
        tm.save()
    return redirect(url_for("index"))


@app.route("/done/<int:task_id>")
def done(task_id):
    if "username" not in session:
        return redirect(url_for("login"))
    tm = TaskManager(get_user_tasks_file(session["username"]))
    tm.complete_task(task_id)
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>")
def delete(task_id):
    if "username" not in session:
        return redirect(url_for("login"))
    tm = TaskManager(get_user_tasks_file(session["username"]))
    tm.delete_task(task_id)
    return redirect(url_for("index"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        users = load_users()
        if username in users and users[username] == hash_password(password):
            session["username"] = username
            return redirect(url_for("index"))
        error = "Грешно потребителско име или парола."
    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        users = load_users()
        if username in users:
            error = "Потребителят вече съществува."
        elif not username or not password:
            error = "Попълни всички полета."
        else:
            users[username] = hash_password(password)
            save_users(users)
            session["username"] = username
            return redirect(url_for("index"))
    return render_template("register.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/ai", methods=["POST"])
def ai_chat():
    if "username" not in session:
        return {"error": "Не си влязла"}, 401
    
    user_message = request.json.get("message", "")
    username = session["username"]
    
    tm = TaskManager(get_user_tasks_file(username))
    
    total = len(tm.tasks)
    done = len([t for t in tm.tasks if t.done])
    overdue = [t for t in tm.tasks if t.is_overdue()]
    pending = [t for t in tm.tasks if not t.done]
    
    tasks_info = f"""
Потребител: {username}
Общо задачи: {total}
Завършени: {done}
Незавършени: {len(pending)}
Просрочени: {len(overdue)}

Незавършени задачи:
{chr(10).join([f'- {t.title} (приоритет: {t.priority}, категория: {t.category}, deadline: {t.deadline or "няма"})' for t in pending]) or "Няма"}

Просрочени задачи:
{chr(10).join([f'- {t.title} (deadline: {t.deadline})' for t in overdue]) or "Няма"}
"""

    from google import genai
    client = genai.Client(api_key="AIzaSyAcw8YSJ5xPZyz7CH1-WqN9fkmJinYLhjc")

    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=f"""Ти си личен AI асистент на {username} в планера "Adelina's Planner".
Говориш на български, топло и мотивиращо. Познаваш задачите и даваш конкретни съвети.
Отговаряш кратко — максимум 3-4 изречения.

Информация за задачите:
{tasks_info}

Въпрос на потребителя: {user_message}"""
    )
    return {"reply": response.text}


if __name__ == "__main__":
    app.run(debug=True)

if __name__ == "__main__":
    app.run(debug=True)