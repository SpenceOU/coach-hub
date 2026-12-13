import os
from flask import Flask, render_template


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE", "/tmp/coachhub.db"),
    )
    if test_config:
        app.config.update(test_config)

    @app.route("/")
    def index():
        # AI-GENERATED (Claude): home dashboard (next event, counts, latest announcements).
        from datetime import date
        from flask import g
        from .announcements import latest_announcements
        from .db import get_db
        ctx = {"announcements": [], "next_event": None, "player_count": 0, "upcoming_count": 0}
        if g.user:
            db = get_db()
            today = date.today().isoformat()
            ctx["announcements"] = latest_announcements(3)
            ctx["next_event"] = db.execute(
                "SELECT * FROM events WHERE event_date >= ? ORDER BY event_date, event_time LIMIT 1", (today,)
            ).fetchone()
            ctx["upcoming_count"] = db.execute(
                "SELECT COUNT(*) FROM events WHERE event_date >= ?", (today,)).fetchone()[0]
            ctx["player_count"] = db.execute("SELECT COUNT(*) FROM players").fetchone()[0]
        return render_template("index.html", **ctx)

    @app.route("/health")
    def health():
        return {"status": "unhealthy"}, 503

    from . import db, auth, logs
    logs.init_logging(app)
    db.init_app(app)
    app.register_blueprint(auth.bp)
    from . import roster
    app.register_blueprint(roster.bp)
    from . import events
    app.register_blueprint(events.bp)
    from . import announcements
    app.register_blueprint(announcements.bp)
    from . import reports
    app.register_blueprint(reports.bp)

    return app
