def test_roster_requires_login(client):
    assert client.get("/roster/").status_code == 302


def test_coach_can_add_edit_remove_player(coach):
    coach.post("/roster/add", data={"name": "Jamal", "jersey": "23", "contact": "555-0100"})
    assert b"Jamal" in coach.get("/roster/").data
    coach.post("/roster/1/edit", data={"name": "Jamal J", "jersey": "24", "contact": "555-0100"})
    assert b"Jamal J" in coach.get("/roster/").data
    coach.post("/roster/1/delete")
    assert b"Jamal" not in coach.get("/roster/").data


def test_roster_rejects_non_numeric_jersey_number(coach):
    response = coach.post(
        "/roster/add",
        data={"name": "Jamal", "jersey": "not-a-number", "contact": "555-0100"},
    )

    assert b"Jersey number must be a number." in response.data
    assert b"Jamal" not in coach.get("/roster/").data


def test_parent_cannot_edit_or_see_contacts(app, coach, client):
    coach.post("/roster/add", data={"name": "Jamal", "jersey": "23", "contact": "555-0100"})
    coach.post("/users/new", data={"email": "mom@example.com", "password": "password123",
                                   "role": "parent", "player_id": "1"})
    client.post("/login", data={"email": "mom@example.com", "password": "password123"})
    page = client.get("/roster/").data
    assert b"Jamal" in page and b"555-0100" not in page
    assert client.post("/roster/add", data={"name": "X"}).status_code == 403
