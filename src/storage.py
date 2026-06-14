import sqlite3
import os
import json
import uuid
from datetime import datetime, timedelta
from contextlib import contextmanager


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DATA_DIR, "clipboard.db")
IMAGES_DIR = os.path.join(DATA_DIR, "images")


def ensure_dirs():
    os.makedirs(IMAGES_DIR, exist_ok=True)


@contextmanager
def _connect():
    ensure_dirs()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    with _connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS clipboard_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                type        TEXT NOT NULL,
                content     TEXT,
                image_path  TEXT,
                pinned      INTEGER DEFAULT 0,
                created_at  DATETIME DEFAULT (datetime('now', 'localtime')),
                source_app  TEXT
            );
            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT
            );
            INSERT OR IGNORE INTO settings (key, value) VALUES ('retention_days', '3');
            INSERT OR IGNORE INTO settings (key, value) VALUES ('blacklist', '[]');
        """)
        conn.commit()


def add_text(content: str, source_app: str = None) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO clipboard_history (type, content, source_app) VALUES ('text', ?, ?)",
            (content, source_app)
        )
        conn.commit()
        return cur.lastrowid


def add_image(image_bytes: bytes, source_app: str = None) -> int:
    filename = f"{uuid.uuid4().hex}.png"
    filepath = os.path.join(IMAGES_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(image_bytes)
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO clipboard_history (type, image_path, source_app) VALUES ('image', ?, ?)",
            (filepath, source_app)
        )
        conn.commit()
        return cur.lastrowid


def last_record():
    with _connect() as conn:
        row = conn.execute(
            "SELECT type, content, image_path FROM clipboard_history ORDER BY id DESC LIMIT 1"
        ).fetchone()
        return dict(row) if row else None


def query_list(search: str = None, limit: int = 200):
    with _connect() as conn:
        if search:
            rows = conn.execute(
                "SELECT * FROM clipboard_history WHERE type='text' AND content LIKE ? "
                "ORDER BY pinned DESC, id DESC LIMIT ?",
                (f"%{search}%", limit)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM clipboard_history ORDER BY pinned DESC, id DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return [dict(r) for r in rows]


def pin_item(item_id: int, pinned: bool = True):
    with _connect() as conn:
        conn.execute(
            "UPDATE clipboard_history SET pinned = ? WHERE id = ?",
            (1 if pinned else 0, item_id)
        )
        conn.commit()


def delete_item(item_id: int):
    with _connect() as conn:
        row = conn.execute("SELECT type, image_path FROM clipboard_history WHERE id = ?", (item_id,)).fetchone()
        if row and row["type"] == "image" and row["image_path"]:
            try:
                os.remove(row["image_path"])
            except OSError:
                pass
        conn.execute("DELETE FROM clipboard_history WHERE id = ?", (item_id,))
        conn.commit()


def get_count() -> int:
    with _connect() as conn:
        row = conn.execute("SELECT COUNT(*) as cnt FROM clipboard_history").fetchone()
        return row["cnt"] if row else 0


def cleanup_expired():
    retention_days = int(get_setting("retention_days", "3"))
    cutoff = (datetime.now() - timedelta(days=retention_days)).strftime("%Y-%m-%d %H:%M:%S")
    with _connect() as conn:
        expired_images = conn.execute(
            "SELECT image_path FROM clipboard_history "
            "WHERE pinned = 0 AND created_at <= ? AND type = 'image'",
            (cutoff,)
        ).fetchall()
        for row in expired_images:
            try:
                os.remove(row["image_path"])
            except OSError:
                pass
        conn.execute(
            "DELETE FROM clipboard_history WHERE pinned = 0 AND created_at <= ?",
            (cutoff,)
        )
        conn.commit()


def get_setting(key: str, default: str = None) -> str:
    with _connect() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str):
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        conn.commit()


def get_blacklist() -> list:
    raw = get_setting("blacklist", "[]")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return []


def set_blacklist(apps: list):
    set_setting("blacklist", json.dumps(apps, ensure_ascii=False))
