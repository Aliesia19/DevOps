import pytest

from app import create_app
from app.config import load_config


@pytest.fixture
def client():
    app = create_app({
        "VERSION": "1.0.0",
        "PORT": 8000,
        "TESTING": True,
        "HEALTH_MODE": "healthy"
    })

    with app.test_client() as client:
        yield client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {
        "status": "healthy"
    }


def test_version(client):
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json == {
        "version": "1.0.0"
    }


@pytest.mark.parametrize(
    "path",
    [
        "/health",
        "/version"
    ]
)
def test_routes_return_json(client, path):
    response = client.get(path)

    assert response.content_type == "application/json"


def test_empty_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "")

    with pytest.raises(ValueError):
        load_config()


@pytest.mark.parametrize(
    "port",
    [
        "abc",
        "0",
        "70000",
        "-1"
    ]
)
def test_invalid_port(monkeypatch, port):
    monkeypatch.setenv("APP_VERSION", "1.0.0")
    monkeypatch.setenv("APP_PORT", port)

    with pytest.raises(ValueError):
        load_config()


def test_valid_environment(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "2.0.0")
    monkeypatch.setenv("APP_PORT", "9000")

    config = load_config()

    assert config["VERSION"] == "2.0.0"
    assert config["PORT"] == 9000

def test_invalid_health_mode(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.0.0")
    monkeypatch.setenv("APP_PORT", "8000")
    monkeypatch.setenv("HEALTH_MODE", "invalid")

    with pytest.raises(ValueError):
        load_config()