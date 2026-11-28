
import pytest
import requests


@pytest.mark.parametrize(
    "path, expected_status",
    [
        ("/", 200),
        ("/health.json", 200),
        ("/missing-page", 404),
    ]
)
def test_http_status(
    base_url,
    check_timeout,
    path,
    expected_status
):
    response = requests.get(
        f"{base_url}{path}",
        timeout=check_timeout
    )

    assert response.status_code == expected_status


def test_homepage_release(base_url, check_timeout):
    response = requests.get(
        f"{base_url}/",
        timeout=check_timeout
    )

    assert response.status_code == 200
    assert "devops7docker pull nginx:1.29.3-alpine-student-12" in response.text


def test_health_json(base_url, expected_release, check_timeout):
    response = requests.get(
        f"{base_url}/health.json",
        timeout=check_timeout
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, dict)
    assert data.get("status") == "ok"
    assert data.get("release") == expected_release

