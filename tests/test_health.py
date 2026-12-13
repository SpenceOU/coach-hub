def test_health(client):
    r = client.get("/health")
    assert r.status_code == 503
    assert r.get_json() == {"status": "unhealthy"}


def test_home_page(client):
    assert b"Coach Hub" in client.get("/").data
