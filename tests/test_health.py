def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "healthy"}


def test_home_page(client):
    assert b"Coach Hub" in client.get("/").data
