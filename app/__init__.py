
import os
import uuid

from flask import Flask, g

from app.database import init_db


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SERVICE_VERSION=os.getenv("SERVICE_VERSION", "v1"),
        DATABASE_PATH=os.getenv(
            "DATABASE_PATH",
            "data/submissions.db"
        ),
        LOG_PATH=os.getenv(
            "LOG_PATH",
            "logs/service.jsonl"
        ),
        SIMULATE_CONFIRMATION_FAILURE=os.getenv(
            "SIMULATE_CONFIRMATION_FAILURE",
            "false"
        ).lower() == "true"
    )

    if test_config:
        app.config.update(test_config)

    @app.before_request
    def assign_request_id():
        g.request_id = str(uuid.uuid4())

    @app.after_request
    def add_request_id(response):
        response.headers["X-Request-ID"] = g.get(
            "request_id",
            ""
        )
        return response

    from app.routes import main

    app.register_blueprint(main)

    init_db(app)

    return app
