import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "audit.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS processed_docs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            filename    TEXT    NOT NULL,
            processed_at TEXT   NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'success',
            summary     TEXT,
            extracted_data TEXT,
            qa_answers  TEXT,
            error_message TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_result(filename: str, output: dict):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO processed_docs
            (filename, processed_at, status, summary, extracted_data, qa_answers)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        filename,
        datetime.now().isoformat(),
        "success",
        output.get("summary", ""),
        json.dumps(output.get("extracted_data", {})),
        json.dumps(output.get("qa_answers", {})),
    ))
    conn.commit()
    conn.close()


def save_error(filename: str, error: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO processed_docs
            (filename, processed_at, status, error_message)
        VALUES (?, ?, ?, ?)
    """, (filename, datetime.now().isoformat(), "error", error))
    conn.commit()
    conn.close()


def get_all_results():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM processed_docs ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_result_by_id(doc_id: int):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM processed_docs WHERE id = ?", (doc_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None
