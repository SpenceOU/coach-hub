from coachhub.db import get_db
from coachhub.reports import attendance_rows


def _setup(coach):
    coach.post("/roster/add", data={"name": "Jamal", "jersey": "23", "contact": ""})
    coach.post("/roster/add", data={"name": "Ty", "jersey": "5", "contact": ""})
    for i in range(1, 5):
        coach.post("/schedule/add", data={"kind": "practice", "title": f"P{i}", "event_date": f"2027-01-0{i}",
                                          "event_time": "17:00", "location": "Gym"})


def test_report_requires_login(client):
    assert client.get("/reports/attendance").status_code == 302


def test_report_counts_and_percentages(app, coach):
    _setup(coach)
    coach.post("/attendance/1", data={"present": ["1", "2"]})
    coach.post("/attendance/2", data={"present": ["1"]})
    coach.post("/attendance/3", data={"present": ["1"]})
    coach.post("/attendance/4", data={"present": ["1"]})
    with app.app_context():
        rows = {r["name"]: r for r in attendance_rows(get_db())}
    assert rows["Jamal"]["attended"] == 4 and rows["Jamal"]["percent"] == 100
    assert rows["Ty"]["attended"] == 1 and rows["Ty"]["recorded"] == 4
    assert rows["Ty"]["percent"] == 25 and rows["Ty"]["low"] is True


def test_events_without_attendance_do_not_count(app, coach):
    _setup(coach)
    coach.post("/attendance/1", data={"present": ["1"]})
    with app.app_context():
        rows = {r["name"]: r for r in attendance_rows(get_db())}
    assert rows["Jamal"]["recorded"] == 1


def test_player_with_no_data_shows_message(coach):
    coach.post("/roster/add", data={"name": "Newbie", "jersey": "", "contact": ""})
    assert b"No data yet" in coach.get("/reports/attendance").data


def test_report_page_flags_low_attendance(coach):
    _setup(coach)
    coach.post("/attendance/1", data={"present": ["1"]})
    page = coach.get("/reports/attendance").data.decode()
    assert 'class="low"' in page and "Ty" in page
