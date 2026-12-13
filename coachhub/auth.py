import functools
import re
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from .db import get_db
from .logs import log_failed_login

bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return wrapped


def coach_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        if g.user["role"] != "coach":
            return ("Coaches only.", 403)
        return view(**kwargs)
    return wrapped


def _create_user(email, password, role, player_id=None):
    """Validate and insert a user. Returns an error string or None."""
    email = (email or "").strip().lower()
    if not EMAIL_RE.match(email):
        return "Please enter a valid email address."
    if len(password or "") < 8:
        return "Password must be at least 8 characters."
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        return "That email is already registered."
    db.execute(
        "INSERT INTO users (email, password_hash, role, player_id) VALUES (?, ?, ?, ?)",
        (email, generate_password_hash(password), role, player_id),
    )
    db.commit()
    return None


@bp.route("/register", methods=("GET", "POST"))
def register():
    if request.method == "POST":
        error = _create_user(request.form.get("email"), request.form.get("password"), "coach")
        if error is None:
            flash("Account created. Please log in.")
            return redirect(url_for("auth.login"))
        flash(error)
    return render_template("register.html")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user is None or not check_password_hash(user["password_hash"], request.form.get("password") or ""):
            flash("Incorrect email or password.")
            log_failed_login()
        else:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("index"))
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@bp.route("/users/new", methods=("GET", "POST"))
@coach_required
def new_user():
    # AI-GENERATED (Claude): linking a player/parent account to one roster player
    # so parents only see their own child. Reviewed and tested by Spencer.
    db = get_db()
    players = db.execute("SELECT id, name FROM players ORDER BY name").fetchall()
    if request.method == "POST":
        role = request.form.get("role")
        raw_player = (request.form.get("player_id") or "").strip()
        player_id = None
        if role not in ("player", "parent"):
            flash("Choose player or parent.")
        elif raw_player and not (
            raw_player.isdigit()
            and db.execute("SELECT 1 FROM players WHERE id = ?", (int(raw_player),)).fetchone()
        ):
            flash("Choose a player from the list.")
        else:
            player_id = int(raw_player) if raw_player else None
            error = _create_user(request.form.get("email"), request.form.get("password"), role, player_id)
            flash(error or "Account created.")
    return render_template("new_user.html", players=players)
