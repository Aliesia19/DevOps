
import re

from flask import (
    Blueprint,
    current_app,
    g,
    jsonify,
    request
)

from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

from app.database import (
    create_submission,
    get_submission,
    get_submission_by_key
)

from app.logging_config import log_event


main = Blueprint("main", __name__)

SUBMISSION_REQUESTS = Counter(
    "submission_requests_total",
    "Total POST submission requests",
    ["version", "status"]
)


def make_response(data, status):
    version = current_app.config["SERVICE_VERSION"]

    SUBMISSION_REQUESTS.labels(
        version=version,
        status=str(status)
    ).inc()

    return jsonify(data), status


def submission_to_dict(submission):
    return {
        "id": submission["id"],
        "group_code": submission["group_code"],
        "submission_key": submission["submission_key"],
        "created_at": submission["created_at"]
    }


@main.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "version": current_app.config["SERVICE_VERSION"]
    }), 200


@main.route("/metrics", methods=["GET"])
def metrics():
    return (
        generate_latest(),
        200,
        {"Content-Type": CONTENT_TYPE_LATEST}
    )


@main.route("/submissions", methods=["POST"])
def create_submission_route():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        log_event(
            "submission_rejected",
            400,
            g.request_id
        )

        return make_response({
            "error": "Request body must be a JSON object"
        }, 400)

    group_code = data.get("group_code")
    submission_key = data.get("submission_key")

    if not isinstance(group_code, str) or not re.fullmatch(
        r"SE-\d{2}",
        group_code
    ):
        log_event(
            "submission_rejected",
            400,
            g.request_id
        )

        return make_response({
            "error": "Invalid group_code. Expected format: SE-01"
        }, 400)

    if (
        not isinstance(submission_key, str)
        or not submission_key.strip()
        or len(submission_key) > 100
    ):
        log_event(
            "submission_rejected",
            400,
            g.request_id
        )

        return make_response({
            "error": "Invalid submission_key"
        }, 400)

    existing = get_submission_by_key(submission_key)

    if existing:
        if existing["group_code"] != group_code:
            log_event(
                "submission_rejected",
                409,
                g.request_id,
                submission_id=existing["id"]
            )

            return make_response({
                "error": "Submission key already belongs to another group"
            }, 409)

        log_event(
            "submission_reused",
            200,
            g.request_id,
            submission_id=existing["id"]
        )

        return make_response({
            "message": "Submission already exists",
            "submission": submission_to_dict(existing)
        }, 200)

    submission = create_submission(
        group_code,
        submission_key
    )

    submission_id = submission["id"]

    log_event(
        "submission_saved",
        201,
        g.request_id,
        submission_id=submission_id
    )

    if (
        current_app.config["SERVICE_VERSION"] == "v2"
        and current_app.config["SIMULATE_CONFIRMATION_FAILURE"]
    ):
        log_event(
            "confirmation_failed",
            503,
            g.request_id,
            submission_id=submission_id,
            reason="Simulated confirmation service failure"
        )

        return make_response({
            "error": "Confirmation service unavailable",
            "submission_id": submission_id,
            "request_id": g.request_id
        }, 503)

    return make_response({
        "message": "Submission created successfully",
        "submission": submission_to_dict(submission)
    }, 201)


@main.route("/submissions/<int:submission_id>", methods=["GET"])
def get_submission_route(submission_id):
    submission = get_submission(submission_id)

    if submission is None:
        return jsonify({
            "error": "Submission not found"
        }), 404

    return jsonify({
        "submission": submission_to_dict(submission)
    }), 200
