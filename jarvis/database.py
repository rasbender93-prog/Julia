import json
import sqlite3
from datetime import datetime, timezone
from .config import DB_PATH


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL,
            content TEXT NOT NULL, created_at TEXT NOT NULL)""")
        columns = {row["name"] for row in c.execute("PRAGMA table_info(messages)")}
        if "metadata" not in columns:
            c.execute("ALTER TABLE messages ADD COLUMN metadata TEXT")
        c.execute("""CREATE TABLE IF NOT EXISTS jarvis_settings(
            key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS audit(
            id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
            details TEXT NOT NULL, created_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS media_tasks(
            id TEXT PRIMARY KEY, surface TEXT NOT NULL, model TEXT NOT NULL,
            prompt TEXT NOT NULL, status TEXT NOT NULL, submitted_at TEXT NOT NULL,
            provider_task_id TEXT NOT NULL, media_urls TEXT NOT NULL DEFAULT '[]')""")
        c.execute("""CREATE TABLE IF NOT EXISTS triposplat_tasks(
            id TEXT PRIMARY KEY, input_name TEXT NOT NULL, status TEXT NOT NULL,
            created_at TEXT NOT NULL, output_path TEXT, output_format TEXT NOT NULL,
            gaussian_count INTEGER NOT NULL, error TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS orchestration_tasks(
            id TEXT PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL,
            priority TEXT NOT NULL, assigned_to TEXT NOT NULL, suggested_agent TEXT NOT NULL,
            status TEXT NOT NULL, approval_required INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS orchestration_messages(
            id TEXT PRIMARY KEY, task_id TEXT NOT NULL, sender TEXT NOT NULL,
            recipient TEXT NOT NULL, act TEXT NOT NULL, body TEXT NOT NULL,
            created_at TEXT NOT NULL, FOREIGN KEY(task_id) REFERENCES orchestration_tasks(id))""")
        c.execute("""CREATE TABLE IF NOT EXISTS orchestration_events(
            id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
            event TEXT NOT NULL, details TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(task_id) REFERENCES orchestration_tasks(id))""")
        c.execute("""CREATE TABLE IF NOT EXISTS agent_runs(
            id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
            agent_id TEXT NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL,
            exit_code INTEGER, summary TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(task_id) REFERENCES orchestration_tasks(id))""")


def save_message(role, content, metadata=None):
    serialized = json.dumps(metadata, ensure_ascii=False) if metadata else None
    with connect() as c:
        c.execute("INSERT INTO messages(role,content,created_at,metadata) VALUES(?,?,?,?)",
            (role, content, datetime.now(timezone.utc).isoformat(), serialized))


def get_history(limit=16):
    with connect() as c:
        rows = c.execute("SELECT role,content,metadata FROM messages ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    result = []
    for row in reversed(rows):
        item = {"role": row["role"], "content": row["content"]}
        if row["metadata"]:
            try:
                metadata = json.loads(row["metadata"])
                if isinstance(metadata, dict):
                    item.update(metadata)
            except (TypeError, json.JSONDecodeError):
                pass
        result.append(item)
    return result


def clear_history():
    with connect() as c:
        c.execute("DELETE FROM messages")


def audit(action, details):
    with connect() as c:
        c.execute("INSERT INTO audit(action,details,created_at) VALUES(?,?,?)",
            (action, details, datetime.now(timezone.utc).isoformat()))
