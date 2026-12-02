
from app import create_app


def test_v2_failure_preserves_submission(tmp_path):
    database_path = tmp_path / "shared.db"
    log_path = tmp_path / "v2.jsonl"

    app = create_app({
        "TESTING": True,
        "SERVICE_VERSION": "v2",
        "DATABASE_PATH": str(database_path),
        "LOG_PATH": str(log_path),
        "SIMULATE_CONFIRMATION_FAILURE": True
    })

    client = app.test_client()

    payload = {
        "group_code": "SE-01",
        "submission_key": "failure-test-001"
    }

    response = client.post(
        "/submissions",
        json=payload
    )

    assert response.status_code == 503

    submission_id = response.json["submission_id"]

    saved = client.get(
        f"/submissions/{submission_id}"
    )

    assert saved.status_code == 200

    submission = saved.json["submission"]

    assert submission["submission_key"] == "failure-test-001"
    assert submission["group_code"] == "SE-01"

    retry = client.post(
        "/submissions",
        json=payload
    )

    assert retry.status_code == 200

    assert (
        retry.json["submission"]["id"]
        == submission_id
    )

    health = client.get("/health")

    assert health.status_code == 200
    assert health.json["version"] == "v2"
