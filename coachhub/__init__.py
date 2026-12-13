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
        from flask import g
        from .announcements import latest_announcements
        announcements = latest_announcements(3) if g.user else []
        return render_template("index.html", announcements=announcements)

    @app.route("/health")
    def health():
        return {"status": "healthy"}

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
