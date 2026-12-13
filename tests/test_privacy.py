def _roster(coach):
    coach.post("/roster/add", data={"name": "Jamal", "jersey": "23", "contact": "555-0100"})
    coach.post("/roster/add", data={"name": "Ty", "jersey": "5", "contact": "555-0199"})


def _login_new(coach, client, email, role, player_id=""):
    coach.post("/users/new", data={"email": email, "password": "password123", "role": role, "player_id": player_id})
    client.post("/login", data={"email": email, "password": "password123"})


def test_parent_only_sees_own_child_on_roster(coach, client):
    _roster(coach)
    _login_new(coach, client, "mom@example.com", "parent", "2")
    page = client.get("/roster/").data
    assert b"Ty" in page and b"Jamal" not in page


def test_unlinked_parent_sees_no_players(coach, client):
    _roster(coach)
    _login_new(coach, client, "dad@example.com", "parent")
    page = client.get("/roster/").data
    assert b"Jamal" not in page and b"Ty" not in page
    assert b"No player is linked" in page


def test_parent_report_only_shows_own_child(coach, client):
    _roster(coach)
    coach.post("/schedule/add", data={"kind": "practice", "title": "P1", "event_date": "2027-01-05",
                                      "event_time": "17:00", "location": "Gym"})
    coach.post("/attendance/1", data={"present": ["1", "2"]})
    _login_new(coach, client, "mom@example.com", "parent", "1")
    page = client.get("/reports/attendance").data
    assert b"Jamal" in page and b"Ty" not in page


def test_coach_still_sees_full_roster_and_report(coach):
    _roster(coach)
    assert b"Jamal" in coach.get("/roster/").data and b"Ty" in coach.get("/roster/").data
    page = coach.get("/reports/attendance").data
    assert b"Jamal" in page and b"Ty" in page


def test_invalid_linked_player_is_rejected(coach):
    _roster(coach)
    r = coach.post("/users/new", data={"email": "x@example.com", "password": "password123",
                                       "role": "parent", "player_id": "999"})
    assert b"Choose a player from the list." in r.data
    r = coach.post("/users/new", data={"email": "y@example.com", "password": "password123",
                                       "role": "parent", "player_id": "abc"})
    assert b"Choose a player from the list." in r.data


def test_old_database_is_upgraded_with_player_id_column(tmp_path):
    import sqlite3
    from coachhub import create_app
    path = str(tmp_path / "old.db")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, "
                "password_hash TEXT NOT NULL, role TEXT NOT NULL)")
    con.commit(); con.close()
    create_app({"TESTING": True, "DATABASE": path, "SECRET_KEY": "t"})
    cols = [r[1] for r in sqlite3.connect(path).execute("PRAGMA table_info(users)")]
    assert "player_id" in cols
