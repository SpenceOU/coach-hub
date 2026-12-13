import sqlite3
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    _add_missing_columns(db)


def _add_missing_columns(db):
    """Upgrade databases created before a column existed (e.g. the Docker volume from the MVP)."""
    user_columns = [row["name"] for row in db.execute("PRAGMA table_info(users)")]
    if "player_id" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN player_id INTEGER REFERENCES players(id) ON DELETE SET NULL")
        db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
