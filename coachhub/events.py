from datetime import datetime
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from .auth import coach_required, login_required
from .db import get_db

bp = Blueprint("events", __name__)


def _valid_date_time(d, t):
    try:
        datetime.strptime(d, "%Y-%m-%d")
        datetime.strptime(t, "%H:%M")
        return True
    except (ValueError, TypeError):
        return False


@bp.route("/schedule")
@login_required
def schedule():
    events = get_db().execute("SELECT * FROM events ORDER BY event_date, event_time").fetchall()
    return render_template("schedule.html", events=events)


@bp.route("/schedule/add", methods=("GET", "POST"))
@coach_required
def add_event():
    if request.method == "POST":
        f = request.form
        kind, title, loc = f.get("kind"), (f.get("title") or "").strip(), (f.get("location") or "").strip()
        if kind not in ("practice", "game") or not title or not loc:
            flash("Type, title, and location are required.")
        elif not _valid_date_time(f.get("event_date"), f.get("event_time")):
            flash("Enter a valid date and time.")
        else:
            db = get_db()
            db.execute(
                "INSERT INTO events (kind, title, event_date, event_time, location) VALUES (?, ?, ?, ?, ?)",
                (kind, title, f["event_date"], f["event_time"], loc),
            )
            db.commit()
            return redirect(url_for("events.schedule"))
    return render_template("event_form.html")


@bp.route("/schedule/<int:event_id>/cancel", methods=("POST",))
@coach_required
def cancel_event(event_id):
    db = get_db()
    db.execute("DELETE FROM events WHERE id = ?", (event_id,))
    db.commit()
    return redirect(url_for("events.schedule"))


@bp.route("/attendance/<int:event_id>", methods=("GET", "POST"))
@coach_required
def attendance(event_id):
    db = get_db()
    event = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if event is None:
        abort(404)
    players = db.execute("SELECT * FROM players ORDER BY name").fetchall()
    if request.method == "POST":
        present_ids = {int(x) for x in request.form.getlist("present") if x.isdigit()}
        for p in players:
            db.execute(
                "INSERT INTO attendance (event_id, player_id, present) VALUES (?, ?, ?) "
                "ON CONFLICT(event_id, player_id) DO UPDATE SET present = excluded.present",
                (event_id, p["id"], 1 if p["id"] in present_ids else 0),
            )
        db.commit()
        flash("Attendance saved.")
        return redirect(url_for("events.attendance", event_id=event_id))
    saved = {r["player_id"]: r["present"] for r in db.execute(
        "SELECT player_id, present FROM attendance WHERE event_id = ?", (event_id,))}
    return render_template("attendance.html", event=event, players=players, saved=saved)
