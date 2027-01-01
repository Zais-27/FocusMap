from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import math
import re

app = Flask(__name__)

import os

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "focusmap-local-development-key"
)

app.config["DATABASE"] = "focusmap.db"


def get_db_connection():
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            duration INTEGER NOT NULL,
            focus INTEGER NOT NULL,
            difficulty INTEGER NOT NULL,
            sleep REAL NOT NULL,
            method TEXT NOT NULL,
            session_time TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

def validate_session(form):
    errors = []

    subject = form.get("subject", "").strip()
    method = form.get("method", "")
    session_time = form.get("session_time", "")

    # Subject validation
    if not subject:
        errors.append("Subject cannot be empty.")
    elif len(subject) > 100:
        errors.append("Subject must be 100 characters or less.")

    # Duration validation
    try:
        duration = int(form.get("duration", ""))

        if not 1 <= duration <= 1440:
            errors.append("Duration must be between 1 and 1440 minutes.")

    except (ValueError, TypeError):
        errors.append("Duration must be a valid integer.")

    # Focus validation
    try:
        focus = int(form.get("focus", ""))

        if not 1 <= focus <= 10:
            errors.append("Focus must be between 1 and 10.")

    except (ValueError, TypeError):
        errors.append("Focus must be a valid integer.")

    # Difficulty validation
    try:
        difficulty = int(form.get("difficulty", ""))

        if not 1 <= difficulty <= 10:
            errors.append("Difficulty must be between 1 and 10.")

    except (ValueError, TypeError):
        errors.append("Difficulty must be a valid integer.")

    # Sleep validation
    # Sleep validation
    try:
        sleep = float(form.get("sleep", ""))

        if not math.isfinite(sleep):
            errors.append("Sleep must be a finite number.")

        elif not 0 <= sleep <= 24:
            errors.append("Sleep must be between 0 and 24 hours.")

    except (ValueError, TypeError):
        errors.append("Sleep must be a valid number.")

    # Study method validation
    allowed_methods = [
        "Practice Problems",
        "Reading",
        "Watching Videos",
        "Flashcards",
        "Notes"
    ]

    if method not in allowed_methods:
        errors.append("Invalid study method.")

    # Time validation
    if not re.fullmatch(
        r"([01]\d|2[0-3]):[0-5]\d",
        session_time
    ):
        errors.append("Invalid session time.")

    return errors


def calculate_insights(connection):

    rows = connection.execute("""
        SELECT
            duration,
            focus,
            sleep,
            method,
            session_time
        FROM study_sessions
    """).fetchall()

    insights = {
        "best_time": None,
        "best_method": None,
        "best_sleep": None,
        "best_duration": None,
        "enough_data": len(rows) >= 10
    }

    # Require at least 10 sessions for insights
    if len(rows) < 10:
        return insights

    time_groups = {
        "Morning (06:00–11:59)": [],
        "Afternoon (12:00–17:59)": [],
        "Evening (18:00–23:59)": [],
        "Night (00:00–05:59)": []
    }

    method_groups = {}

    sleep_groups = {
        "Less than 7 hours": [],
        "7–9 hours": [],
        "More than 9 hours": []
    }

    duration_groups = {
        "Less than 30 min": [],
        "30–60 min": [],
        "61–90 min": [],
        "More than 90 min": []
    }

    for row in rows:

        focus = row["focus"]
        hour = int(row["session_time"].split(":")[0])

        # Study time
        if 6 <= hour < 12:
            time_groups["Morning (06:00–11:59)"].append(focus)
        elif 12 <= hour < 18:
            time_groups["Afternoon (12:00–17:59)"].append(focus)
        elif 18 <= hour < 24:
            time_groups["Evening (18:00–23:59)"].append(focus)
        else:
            time_groups["Night (00:00–05:59)"].append(focus)

        # Study method
        method = row["method"]

        if method not in method_groups:
            method_groups[method] = []

        method_groups[method].append(focus)

        # Sleep duration
        sleep = row["sleep"]

        if sleep < 7:
            sleep_groups["Less than 7 hours"].append(focus)
        elif sleep <= 9:
            sleep_groups["7–9 hours"].append(focus)
        else:
            sleep_groups["More than 9 hours"].append(focus)

        # Session duration
        duration = row["duration"]

        if duration < 30:
            duration_groups["Less than 30 min"].append(focus)
        elif duration <= 60:
            duration_groups["30–60 min"].append(focus)
        elif duration <= 90:
            duration_groups["61–90 min"].append(focus)
        else:
            duration_groups["More than 90 min"].append(focus)

    def find_best_group(groups):

        # At least 3 sessions per group
        valid_groups = {
            name: scores
            for name, scores in groups.items()
            if len(scores) >= 3
        }

        if not valid_groups:
            return None

        best_name = max(
            valid_groups,
            key=lambda name: sum(valid_groups[name]) / len(valid_groups[name])
        )

        scores = valid_groups[best_name]

        return {
            "name": best_name,
            "average_focus": round(sum(scores) / len(scores), 1),
            "count": len(scores)
        }

    insights["best_time"] = find_best_group(time_groups)
    insights["best_method"] = find_best_group(method_groups)
    insights["best_sleep"] = find_best_group(sleep_groups)
    insights["best_duration"] = find_best_group(duration_groups)

    return insights

@app.route("/")
def home():

    connection = get_db_connection()
    connection.row_factory = sqlite3.Row

    # Get the 5 most recent sessions
    sessions = connection.execute("""
        SELECT * FROM study_sessions
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    # Calculate overall statistics
    stats = connection.execute("""
        SELECT
            COUNT(*) AS total_sessions,
            COALESCE(SUM(duration), 0) AS total_minutes,
            COALESCE(AVG(focus), 0) AS average_focus,
            COALESCE(AVG(difficulty), 0) AS average_difficulty
        FROM study_sessions
    """).fetchone()

    # Calculate statistics for each subject
    subject_rows = connection.execute("""
        SELECT
            subject,
            COUNT(*) AS session_count,
            SUM(duration) AS total_minutes,
            ROUND(AVG(focus), 1) AS average_focus,
            ROUND(AVG(difficulty), 1) AS average_difficulty
        FROM study_sessions
        GROUP BY subject
        ORDER BY total_minutes DESC
    """).fetchall()
    insights = calculate_insights(connection)
    connection.close()

    # Convert overall study time to hours
    total_hours = round(stats["total_minutes"] / 60, 1)

    average_focus = round(stats["average_focus"], 1)
    average_difficulty = round(stats["average_difficulty"], 1)

    # Prepare subject statistics for HTML
    subject_stats = []

    for row in subject_rows:

        subject_stats.append({
            "subject": row["subject"],
            "session_count": row["session_count"],
            "total_hours": round(row["total_minutes"] / 60, 1),
            "average_focus": row["average_focus"],
            "average_difficulty": row["average_difficulty"]
        })

    chart_labels = []
    chart_hours = []
    chart_focus = []

    for subject in subject_stats:

        chart_labels.append(subject["subject"])
        chart_hours.append(subject["total_hours"])
        chart_focus.append(subject["average_focus"])

    best_subject = None

    if subject_stats:
        best_subject = max(
            subject_stats,
            key=lambda item: item["average_focus"]
        )

    return render_template(
        "index.html",
        sessions=sessions,
        total_sessions=stats["total_sessions"],
        total_hours=total_hours,
        average_focus=average_focus,
        average_difficulty=average_difficulty,
        subject_stats=subject_stats,
        best_subject=best_subject,
        chart_labels=chart_labels,
        chart_hours=chart_hours,
        chart_focus=chart_focus,
        insights=insights
    )

@app.route("/sessions")
def all_sessions():

    connection = get_db_connection()
    connection.row_factory = sqlite3.Row

    sessions = connection.execute("""
        SELECT * FROM study_sessions
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return render_template(
        "sessions.html",
        sessions=sessions
    )

@app.route("/add-session", methods=["GET", "POST"])
def add_session():

    if request.method == "POST":

        errors = validate_session(request.form)

        if errors:
            return render_template(
                "add_session.html",
                errors=errors,
                form_data=request.form
            ), 400

        subject = request.form["subject"].strip()
        duration = int(request.form["duration"])
        focus = int(request.form["focus"])
        difficulty = int(request.form["difficulty"])
        sleep = float(request.form["sleep"])
        method = request.form["method"]
        session_time = request.form["session_time"]

        connection = get_db_connection()

        connection.execute("""
            INSERT INTO study_sessions
            (subject, duration, focus, difficulty, sleep, method, session_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            subject,
            duration,
            focus,
            difficulty,
            sleep,
            method,
            session_time
        ))

        connection.commit()
        connection.close()

        flash("Study session added successfully!", "success")

        return redirect(url_for("home"))

    return render_template(
        "add_session.html",
        errors=[],
        form_data={}
    )

@app.route("/delete-session/<int:session_id>", methods=["POST"])
def delete_session(session_id):

    connection = get_db_connection()

    cursor = connection.execute("""
        DELETE FROM study_sessions
        WHERE id = ?
    """, (session_id,))

    deleted_count = cursor.rowcount

    connection.commit()
    connection.close()

    if deleted_count == 0:
        return "Session not found", 404

    flash("Study session deleted successfully!", "success")

    return redirect(url_for("home"))

@app.route("/edit-session/<int:session_id>", methods=["GET", "POST"])
def edit_session(session_id):

    connection = get_db_connection()
    connection.row_factory = sqlite3.Row

    session = connection.execute("""
        SELECT * FROM study_sessions
        WHERE id = ?
    """, (session_id,)).fetchone()

    if session is None:
        connection.close()
        return "Session not found", 404

    if request.method == "POST":

        errors = validate_session(request.form)

        if errors:
            connection.close()

            return render_template(
                "edit_session.html",
                session=request.form,
                errors=errors
            ), 400

        subject = request.form["subject"]
        duration = request.form["duration"]
        focus = request.form["focus"]
        difficulty = request.form["difficulty"]
        sleep = request.form["sleep"]
        method = request.form["method"]
        session_time = request.form["session_time"]

        connection.execute("""
            UPDATE study_sessions
            SET subject = ?,
                duration = ?,
                focus = ?,
                difficulty = ?,
                sleep = ?,
                method = ?,
                session_time = ?
            WHERE id = ?
        """, (
            subject,
            duration,
            focus,
            difficulty,
            sleep,
            method,
            session_time,
            session_id
        ))

        connection.commit()
        connection.close()

        flash("Study session updated successfully!", "success")

        return redirect(url_for("home"))

    connection.close()

    return render_template(
        "edit_session.html",
        session=session,
        errors=[]
    )

if __name__ == "__main__":
    init_db()
    app.run(debug=True)