import pytest
from coachhub import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db"), "SECRET_KEY": "test"})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def coach(client):
    client.post("/register", data={"email": "coach@example.com", "password": "password123"})
    client.post("/login", data={"email": "coach@example.com", "password": "password123"})
    return client
