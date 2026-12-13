def _make_parent(coach, client):
    coach.post("/users/new", data={"email": "mom@example.com", "password": "password123", "role": "parent"})
    client.post("/login", data={"email": "mom@example.com", "password": "password123"})


def test_announcements_require_login(client):
    assert client.get("/announcements/").status_code == 302


def test_coach_posts_announcement_and_parent_reads_it(coach, client):
    coach.post("/announcements/new", data={"title": "Gym closed", "body": "No practice Friday."})
    _make_parent(coach, client)
    page = client.get("/announcements/").data
    assert b"Gym closed" in page and b"No practice Friday." in page
    assert b"Delete" not in page


def test_parent_cannot_post_or_delete(coach, client):
    coach.post("/announcements/new", data={"title": "Hello", "body": "World"})
    _make_parent(coach, client)
    assert client.post("/announcements/new", data={"title": "x", "body": "y"}).status_code == 403
    assert client.post("/announcements/1/delete").status_code == 403


def test_announcement_validation(coach):
    r = coach.post("/announcements/new", data={"title": "", "body": "text"})
    assert b"Title and message are required." in r.data
    r = coach.post("/announcements/new", data={"title": "x" * 101, "body": "text"})
    assert b"100 characters" in r.data
    r = coach.post("/announcements/new", data={"title": "ok", "body": "y" * 1001})
    assert b"1000 characters" in r.data


def test_coach_deletes_announcement(coach):
    coach.post("/announcements/new", data={"title": "Temp", "body": "Remove me"})
    coach.post("/announcements/1/delete")
    assert b"Temp" not in coach.get("/announcements/").data
    assert coach.post("/announcements/99/delete").status_code == 404


def test_home_page_shows_latest_announcement(coach):
    coach.post("/announcements/new", data={"title": "Bus leaves at 5", "body": "Be early."})
    assert b"Bus leaves at 5" in coach.get("/").data


def test_announcement_text_is_escaped(coach):
    coach.post("/announcements/new", data={"title": "<script>alert(1)</script>", "body": "hi"})
    assert b"<script>alert(1)</script>" not in coach.get("/announcements/").data
