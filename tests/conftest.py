
import os
import pytest


@pytest.fixture(scope="session")
def base_url():
    return os.getenv(
        "BASE_URL",
        "http://127.0.0.1:8080"
    ).rstrip("/")


@pytest.fixture(scope="session")
def expected_release():
    return os.getenv(
        "EXPECTED_RELEASE",
        "devops7-student-12"
    )


@pytest.fixture(scope="session")
def check_timeout():
    return float(os.getenv("CHECK_TIMEOUT", "5"))
