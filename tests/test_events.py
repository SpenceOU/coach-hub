def test_coach_schedules_event_and_parent_sees_it(coach, client):
    coach.post("/schedule/add", data={"kind": "game", "title": "vs Eagles", "event_date": "2027-01-10",
                                      "event_time": "18:30", "location": "Main Gym"})
    coach.post("/users/new", data={"email": "mom@example.com", "password": "password123", "role": "parent"})
    client.post("/login", data={"email": "mom@example.com", "password": "password123"})
    assert b"vs Eagles" in client.get("/schedule").data
    assert client.post("/schedule/add", data={}).status_code == 403


def test_invalid_event_date_rejected(coach):
    r = coach.post("/schedule/add", data={"kind": "game", "title": "x", "event_date": "nope",
                                          "event_time": "18:30", "location": "Gym"})
    assert b"valid date" in r.data


def test_take_attendance(coach):
    coach.post("/roster/add", data={"name": "Jamal", "jersey": "23", "contact": ""})
    coach.post("/roster/add", data={"name": "Ty", "jersey": "5", "contact": ""})
    coach.post("/schedule/add", data={"kind": "practice", "title": "Practice", "event_date": "2027-01-11",
                                      "event_time": "17:00", "location": "Gym"})
    coach.post("/attendance/1", data={"present": ["1"]})
    page = coach.get("/attendance/1").data.decode()
    assert page.count("checked") == 1
    coach.post("/attendance/1", data={"present": ["1", "2"]})
    assert coach.get("/attendance/1").data.decode().count("checked") == 2
