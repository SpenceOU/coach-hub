def test_logged_out_home_shows_welcome_and_login_links(client):
    page = client.get("/").data
    assert b"Welcome to Coach Hub" in page and b"Log in" in page


def test_coach_dashboard_shows_counts_and_next_event(coach):
    coach.post("/roster/add", data={"name": "Jamal", "jersey": "23", "contact": ""})
    coach.post("/schedule/add", data={"kind": "game", "title": "vs Eagles", "event_date": "2999-01-10",
                                      "event_time": "18:30", "location": "Main Gym"})
    page = coach.get("/").data.decode()
    assert "vs Eagles" in page and "2999-01-10" in page
    assert "Players on the roster" in page


def test_past_events_are_not_next_event(coach):
    coach.post("/schedule/add", data={"kind": "practice", "title": "Old practice", "event_date": "2000-01-01",
                                      "event_time": "17:00", "location": "Gym"})
    page = coach.get("/").data.decode()
    assert "Old practice" not in page and "nothing scheduled" in page


def test_parent_dashboard_hides_coach_stats(coach, client):
    coach.post("/users/new", data={"email": "mom@example.com", "password": "password123", "role": "parent"})
    client.post("/login", data={"email": "mom@example.com", "password": "password123"})
    assert b"Players on the roster" not in client.get("/").data


def test_schedule_shows_event_type_badge(coach):
    coach.post("/schedule/add", data={"kind": "game", "title": "vs Eagles", "event_date": "2999-01-10",
                                      "event_time": "18:30", "location": "Main Gym"})
    assert b'badge game' in coach.get("/schedule").data
