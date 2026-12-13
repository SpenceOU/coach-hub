import logging
import pytest


@pytest.fixture
def log_lines(caplog):
    # The app logger does not propagate, so attach pytest's capture handler directly.
    logger = logging.getLogger("coachhub")
    logger.addHandler(caplog.handler)
    caplog.set_level(logging.INFO, logger="coachhub")
    yield caplog
    logger.removeHandler(caplog.handler)


def test_requests_are_logged_with_status_and_role(client, log_lines):
    client.get("/")
    assert any("request method=GET path=/ status=200" in m and "role=anonymous" in m
               for m in log_lines.messages)


def test_health_checks_are_not_logged(client, log_lines):
    client.get("/health")
    assert not any("path=/health" in m for m in log_lines.messages)


def test_failed_login_is_logged_without_password(client, log_lines):
    client.post("/login", data={"email": "nobody@example.com", "password": "supersecret1"})
    assert any(m.startswith("login_failed") for m in log_lines.messages)
    assert not any("supersecret1" in m for m in log_lines.messages)


def test_unknown_page_shows_friendly_404(client):
    r = client.get("/no-such-page")
    assert r.status_code == 404 and b"was not found" in r.data


def test_unexpected_error_returns_500_page_and_is_logged(app, client, log_lines):
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.route("/boom")
    def boom():
        raise RuntimeError("test failure")

    r = client.get("/boom")
    assert r.status_code == 500 and b"went wrong" in r.data
    assert any(m.startswith("server_error") for m in log_lines.messages)
