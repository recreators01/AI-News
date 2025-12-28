import os
import sqlite3
from datetime import datetime

DB_PATH = os.environ.get("DB_PATH", "ai_news.db")


def _conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    con = _conn()
    cur = con.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            region TEXT NOT NULL,
            language TEXT NOT NULL,
            html TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            region TEXT NOT NULL,
            language TEXT NOT NULL,
            token TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        )
        """
    )
    con.commit()
    con.close()


def save_content(region: str, language: str, html: str):
    con = _conn()
    cur = con.cursor()
    cur.execute(
        "INSERT INTO content (region, language, html, created_at) VALUES (?,?,?,?)",
        (region, language, html, datetime.now().isoformat()),
    )
    con.commit()
    con.close()


def get_latest_content(region: str, language: str) -> str | None:
    con = _conn()
    cur = con.cursor()
    cur.execute(
        "SELECT html FROM content WHERE region=? AND language=? ORDER BY id DESC LIMIT 1",
        (region, language),
    )
    row = cur.fetchone()
    con.close()
    return row[0] if row else None


def add_subscriber(email: str, region: str, language: str) -> str:
    import uuid
    token = uuid.uuid4().hex
    con = _conn()
    cur = con.cursor()
    cur.execute(
        "INSERT INTO subscribers (email, region, language, token, active) VALUES (?,?,?,?,1)",
        (email, region, language, token),
    )
    con.commit()
    con.close()
    return token


def unsubscribe_by_token(token: str) -> bool:
    con = _conn()
    cur = con.cursor()
    cur.execute("UPDATE subscribers SET active=0 WHERE token=?", (token,))
    con.commit()
    ok = cur.rowcount > 0
    con.close()
    return ok


def get_active_subscribers(region: str, language: str) -> list[dict[str, str]]:
    con = _conn()
    cur = con.cursor()
    cur.execute(
        "SELECT email, token FROM subscribers WHERE region=? AND language=? AND active=1",
        (region, language),
    )
    rows = cur.fetchall()
    con.close()
    return [{"email": r[0], "token": r[1]} for r in rows]
