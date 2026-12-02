
import json
from datetime import datetime, timezone
from pathlib import Path

from flask import current_app


def log_event(
    event,
    status,
    request_id,
    submission_id=None,
    **extra
):
    log_path = Path(current_app.config["LOG_PATH"])
    log_path.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": current_app.config["SERVICE_VERSION"],
        "request_id": request_id,
        "event": event,
        "status": status,
        "submission_id": submission_id
    }

    record.update(extra)

    with log_path.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )
