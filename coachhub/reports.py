"""Attendance report: per-player attendance totals and percentages."""
# AI-GENERATED (Claude): the report query and the percentage logic were drafted
# by Claude, then reviewed and tested by Spencer.
from flask import Blueprint, g, render_template
from .auth import login_required
from .db import get_db

bp = Blueprint("reports", __name__, url_prefix="/reports")

# Players below this attendance percentage are flagged for the coach.
LOW_ATTENDANCE_PERCENT = 75


def attendance_rows(db, player_id=None):
    """Return one dict per player: name, jersey, events recorded, attended, percent, low flag.

    Only events where attendance was actually saved count toward the total, so a
    new event with no attendance taken yet does not lower anyone's percentage.
    """
    sql = (
        "SELECT p.id, p.name, p.jersey, COUNT(a.event_id) AS recorded, "
        "COALESCE(SUM(a.present), 0) AS attended "
        "FROM players p LEFT JOIN attendance a ON a.player_id = p.id "
    )
    params = ()
    if player_id is not None:
        sql += "WHERE p.id = ? "
        params = (player_id,)
    sql += "GROUP BY p.id ORDER BY p.name"
    rows = []
    for r in db.execute(sql, params).fetchall():
        percent = round(100 * r["attended"] / r["recorded"]) if r["recorded"] else None
        rows.append({
            "id": r["id"],
            "name": r["name"],
            "jersey": r["jersey"],
            "recorded": r["recorded"],
            "attended": r["attended"],
            "percent": percent,
            "low": percent is not None and percent < LOW_ATTENDANCE_PERCENT,
        })
    return rows


@bp.route("/attendance")
@login_required
def attendance_report():
    # Coaches see the whole team; players and parents only see their linked player.
    db = get_db()
    if g.user["role"] == "coach":
        rows = attendance_rows(db)
    elif g.user["player_id"] is not None:
        rows = attendance_rows(db, g.user["player_id"])
    else:
        rows = []
    return render_template("report.html", rows=rows, threshold=LOW_ATTENDANCE_PERCENT)
