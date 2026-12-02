
import sqlite3

import pytest


@pytest.mark.parametrize(
    "group_code, expected_status",
    [
        ("SE-01", 201),
        ("SE-02", 201),
        ("SE-99", 201),
        ("ABC-01", 400),
        ("SE-1", 400),
        ("SE-001", 400),
        ("se-01", 400),
        ("01-SE", 400),
        ("SE-AB", 400),
        ("", 400)
    ]
)
def test_group_code_validation(
    client,
    app,
    group_code,
    expected_status
):
    response = client.post(
        "/submissions",
        json={
            "group_code": group_code,
            "submission_key": "validation-test"
        }
    )

    assert response.status_code == expected_status

    if expected_status == 400:
        db = sqlite3.connect(app.config["DATABASE_PATH"])

        count = db.execute(
            "SELECT COUNT(*) FROM submissions"
        ).fetchone()[0]

        db.close()

        assert count == 0


def test_create_submission(client):
    response = client.post(
        "/submissions",
        json={
            "group_code": "SE-01",
            "submission_key": "create-test"
        }
    )

    assert response.status_code == 201

    submission = response.json["submission"]

    assert submission["id"] == 1
    assert submission["group_code"] == "SE-01"
    assert submission["submission_key"] == "create-test"


def test_read_submission(client):
    created = client.post(
        "/submissions",
        json={
            "group_code": "SE-01",
            "submission_key": "read-test"
        }
    )

    submission_id = created.json["submission"]["id"]

    response = client.get(
        f"/submissions/{submission_id}"
    )

    assert response.status_code == 200
    assert response.json["submission"]["id"] == submission_id


def test_duplicate_submission(client, app):
    payload = {
        "group_code": "SE-01",
        "submission_key": "duplicate-test"
    }

    first = client.post("/submissions", json=payload)
    second = client.post("/submissions", json=payload)

    assert first.status_code == 201
    assert second.status_code == 200

    first_id = first.json["submission"]["id"]
    second_id = second.json["submission"]["id"]

    assert first_id == second_id

    db = sqlite3.connect(app.config["DATABASE_PATH"])

    count = db.execute(
        """
        SELECT COUNT(*)
        FROM submissions
        WHERE submission_key = ?
        """,
        ("duplicate-test",)
    ).fetchone()[0]

    db.close()

    assert count == 1


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["version"] == "v1"


def test_invalid_json(client):
    response = client.post(
        "/submissions",
        data="invalid-json",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_empty_submission_key(client):
    response = client.post(
        "/submissions",
        json={
            "group_code": "SE-01",
            "submission_key": ""
        }
    )

    assert response.status_code == 400

