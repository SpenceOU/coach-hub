"""Announcements: coaches post team messages and everyone who is logged in can read them."""
# AI-GENERATED (Claude): this module was drafted by Claude, then reviewed,
# tested, and adjusted by Spencer before merging.
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from .auth import coach_required, login_required
from .db import get_db

bp = Blueprint("announcements", __name__, url_prefix="/announcements")

MAX_TITLE = 100
MAX_BODY = 1000


def _clean_announcement(form):
    """Validate the announcement form. Returns ((title, body), None) or (None, error)."""
    title = (form.get("title") or "").strip()
    body = (form.get("body") or "").strip()
    if not title or not body:
        return None, "Title and message are required."
    if len(title) > MAX_TITLE:
        return None, f"Title must be {MAX_TITLE} characters or fewer."
    if len(body) > MAX_BODY:
        return None, f"Message must be {MAX_BODY} characters or fewer."
    return (title, body), None


def latest_announcements(limit=3):
    """Newest announcements first; used by the announcements page and the home page."""
    return get_db().execute(
        "SELECT * FROM announcements ORDER BY created_at DESC, id DESC LIMIT ?", (limit,)
    ).fetchall()


@bp.route("/")
@login_required
def list_announcements():
    return render_template("announcements.html", announcements=latest_announcements(limit=50))


@bp.route("/new", methods=("GET", "POST"))
@coach_required
def new_announcement():
    if request.method == "POST":
        data, error = _clean_announcement(request.form)
        if error:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO announcements (title, body, author_id) VALUES (?, ?, ?)",
                data + (g.user["id"],),
            )
            db.commit()
            flash("Announcement posted.")
            return redirect(url_for("announcements.list_announcements"))
    return render_template("announcement_form.html")


@bp.route("/<int:announcement_id>/delete", methods=("POST",))
@coach_required
def delete_announcement(announcement_id):
    db = get_db()
    if db.execute("SELECT 1 FROM announcements WHERE id = ?", (announcement_id,)).fetchone() is None:
        abort(404)
    db.execute("DELETE FROM announcements WHERE id = ?", (announcement_id,))
    db.commit()
    return redirect(url_for("announcements.list_announcements"))
