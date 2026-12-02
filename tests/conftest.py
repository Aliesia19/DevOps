
import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    database_path = tmp_path / "test.db"
    log_path = tmp_path / "test.jsonl"

    application = create_app({
        "TESTING": True,
        "SERVICE_VERSION": "v1",
        "DATABASE_PATH": str(database_path),
        "LOG_PATH": str(log_path),
        "SIMULATE_CONFIRMATION_FAILURE": False
    })

    yield application


@pytest.fixture
def client(app):
    return app.test_client()
