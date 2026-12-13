"""Request logging and error pages so Cloud Run Logs Explorer shows what the app is doing."""
# AI-GENERATED (Claude): drafted by Claude, reviewed and tested by Spencer.
import logging
import os
import sys
import time
from flask import g, render_template, request

logger = logging.getLogger("coachhub")


def init_logging(app):
    """Log one line per request to stdout (Cloud Run collects stdout automatically)."""
    level = os.environ.get("LOG_LEVEL", "INFO").upper()
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False

    @app.before_request
    def start_timer():
        g.request_started = time.perf_counter()

    @app.after_request
    def log_request(response):
        # /health is called constantly by the deploy check, so keep it out of the logs.
        if request.path != "/health":
            started = getattr(g, "request_started", None)
            ms = round((time.perf_counter() - started) * 1000) if started else -1
            user = getattr(g, "user", None)
            role = user["role"] if user else "anonymous"
            logger.info("request method=%s path=%s status=%s ms=%s role=%s",
                        request.method, request.path, response.status_code, ms, role)
        return response

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="That page was not found."), 404

    @app.errorhandler(500)
    def server_error(error):
        logger.error("server_error path=%s", request.path, exc_info=error)
        return render_template("error.html", code=500, message="Something went wrong on our side."), 500


def log_failed_login():
    """Security event: record failed logins (never the password) so repeated guessing is visible."""
    forwarded = request.headers.get("X-Forwarded-For", request.remote_addr)
    logger.warning("login_failed client=%s", forwarded)
