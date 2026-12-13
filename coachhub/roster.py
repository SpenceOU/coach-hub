from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from .auth import coach_required, login_required
from .db import get_db

bp = Blueprint("roster", __name__, url_prefix="/roster")


def _clean_player(form):
    """Validate and normalize player form data, returning data and an optional error."""
    name = (form.get("name") or "").strip()
    jersey = (form.get("jersey") or "").strip()
    if not name:
        return None, "Name is required."
    if jersey and not jersey.isdigit():
        return None, "Jersey number must be a number."
    return (name, int(jersey) if jersey else None, (form.get("contact") or "").strip()), None


@bp.route("/")
@login_required
def list_players():
    db = get_db()
    # AI-GENERATED (Claude): parents only see the player their account is linked to.
    if g.user["role"] == "parent":
        if g.user["player_id"] is None:
            players = []
        else:
            players = db.execute("SELECT * FROM players WHERE id = ?", (g.user["player_id"],)).fetchall()
    else:
        players = db.execute("SELECT * FROM players ORDER BY name").fetchall()
    return render_template("roster.html", players=players)


@bp.route("/add", methods=("GET", "POST"))
@coach_required
def add_player():
    if request.method == "POST":
        data, error = _clean_player(request.form)
        if error:
            flash(error)
        else:
            db = get_db()
            db.execute("INSERT INTO players (name, jersey, contact) VALUES (?, ?, ?)", data)
            db.commit()
            return redirect(url_for("roster.list_players"))
    return render_template("player_form.html", player=None)


@bp.route("/<int:player_id>/edit", methods=("GET", "POST"))
@coach_required
def edit_player(player_id):
    db = get_db()
    player = db.execute("SELECT * FROM players WHERE id = ?", (player_id,)).fetchone()
    if player is None:
        abort(404)
    if request.method == "POST":
        data, error = _clean_player(request.form)
        if error:
            flash(error)
        else:
            db.execute("UPDATE players SET name = ?, jersey = ?, contact = ? WHERE id = ?", data + (player_id,))
            db.commit()
            return redirect(url_for("roster.list_players"))
    return render_template("player_form.html", player=player)


@bp.route("/<int:player_id>/delete", methods=("POST",))
@coach_required
def delete_player(player_id):
    db = get_db()
    db.execute("DELETE FROM players WHERE id = ?", (player_id,))
    db.commit()
    return redirect(url_for("roster.list_players"))
