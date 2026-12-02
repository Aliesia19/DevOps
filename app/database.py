
import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        database_path = current_app.config["DATABASE_PATH"]

        if database_path != ":memory:":
            Path(database_path).parent.mkdir(parents=True, exist_ok=True)

        g.db = sqlite3.connect(
            database_path,
            timeout=10
        )

        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA busy_timeout = 10000")

    return g.db


def close_db(exception=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db(app):
    with app.app_context():
        db = get_db()

        db.execute("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_code TEXT NOT NULL,
                submission_key TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.commit()

    app.teardown_appcontext(close_db)


def get_submission(submission_id):
    db = get_db()

    return db.execute(
        """
        SELECT id, group_code, submission_key, created_at
        FROM submissions
        WHERE id = ?
        """,
        (submission_id,)
    ).fetchone()


def get_submission_by_key(submission_key):
    db = get_db()

    return db.execute(
        """
        SELECT id, group_code, submission_key, created_at
        FROM submissions
        WHERE submission_key = ?
        """,
        (submission_key,)
    ).fetchone()


def create_submission(group_code, submission_key):
    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO submissions (group_code, submission_key)
        VALUES (?, ?)
        """,
        (group_code, submission_key)
    )

    db.commit()

    return get_submission(cursor.lastrowid)
