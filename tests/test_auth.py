def test_register_and_login(client):
    r = client.post("/register", data={"email": "c@example.com", "password": "password123"})
    assert r.status_code == 302
    r = client.post("/login", data={"email": "c@example.com", "password": "password123"})
    assert r.status_code == 302


def test_bad_password_rejected(client):
    client.post("/register", data={"email": "c@example.com", "password": "password123"})
    r = client.post("/login", data={"email": "c@example.com", "password": "wrongpass"})
    assert b"Incorrect email or password" in r.data


def test_short_password_rejected(client):
    r = client.post("/register", data={"email": "c@example.com", "password": "short"})
    assert b"at least 8" in r.data


def test_passwords_are_hashed(app, client):
    client.post("/register", data={"email": "c@example.com", "password": "password123"})
    import sqlite3
    row = sqlite3.connect(app.config["DATABASE"]).execute("SELECT password_hash FROM users").fetchone()
    assert row[0] != "password123"


def test_player_account_cannot_create_accounts(app, coach, client):
    coach.post("/users/new", data={"email": "p@example.com", "password": "password123", "role": "player"})
    coach.get("/logout")
    client.post("/login", data={"email": "p@example.com", "password": "password123"})
    assert client.get("/users/new").status_code == 403
