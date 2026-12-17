"""Token-keyed server-side persistence for consent and conversation history.

A short token is placed in the page URL (?c=...) so it survives refresh
without relying on browser storage (localStorage can be blocked by
tracking-prevention settings). Consent flags and merged chat messages are
kept on the app host; nothing leaves the server.

Storage backend: SQLite (stdlib ``sqlite3``, WAL mode). Compared to the
previous whole-file JSON blob this gives:

* atomic per-token writes — a crash mid-write can never truncate every
  visitor's history, and concurrent writers no longer race a
  read-modify-write cycle over the whole store (mutations run inside
  ``BEGIN IMMEDIATE`` transactions);
* no write amplification — updating one token no longer rewrites every
  other visitor's data;
* a real migration path — the legacy ``dyadlink_store.json`` is imported
  once, transparently, on first use.

One row per token, one JSON document per row: the app's access pattern is
always whole-record reads and writes, so per-column normalization would
buy nothing here — what SQLite buys is atomicity, isolation and durable
transactions, which are exactly the properties the JSON file lacked.
"""

import json
import sqlite3
import tempfile
import time
from pathlib import Path

_STORE_PATH = Path(tempfile.gettempdir()) / "dyadlink_store.json"
_MAX_TOKENS = 500
_MAX_MESSAGES = 400

_SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    token TEXT PRIMARY KEY,
    data TEXT NOT NULL,
    updated_at REAL NOT NULL
);
"""

_initialized_paths: set[str] = set()


def _db_path() -> Path:
    """The database lives next to the legacy JSON path (tests monkeypatch
    ``_STORE_PATH`` for isolation — deriving both paths from it keeps that
    working)."""
    return _STORE_PATH.with_suffix(".sqlite3")


def _connect() -> sqlite3.Connection:
    path = _db_path()
    conn = sqlite3.connect(str(path), timeout=10.0)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    key = str(path)
    if key not in _initialized_paths:
        conn.executescript(_SCHEMA)
        _initialized_paths.add(key)
        _migrate_legacy(conn)
    return conn


def _migrate_legacy(conn: sqlite3.Connection) -> None:
    """One-shot import of the pre-SQLite JSON store, so upgrading never
    strands existing visitors' consent flags or conversations."""
    legacy = _STORE_PATH
    if not legacy.exists():
        return
    try:
        data = json.loads(legacy.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    if not isinstance(data, dict) or not data:
        return
    now = time.time()
    with conn:
        for token, record in data.items():
            if not isinstance(token, str) or not isinstance(record, dict):
                continue
            conn.execute(
                "INSERT OR IGNORE INTO records (token, data, updated_at)"
                " VALUES (?, ?, ?)",
                (token, json.dumps(record, ensure_ascii=False), now),
            )
    try:
        legacy.rename(legacy.with_suffix(".json.migrated"))
    except OSError:
        pass


def _read(conn: sqlite3.Connection, token: str) -> dict:
    row = conn.execute(
        "SELECT data FROM records WHERE token = ?", (token,)
    ).fetchone()
    if not row:
        return {}
    try:
        record = json.loads(row[0])
    except (TypeError, json.JSONDecodeError):
        return {}
    return record if isinstance(record, dict) else {}


def _mutate(token: str, fn) -> None:
    """Read-modify-write one token's record inside a single immediate
    transaction — atomic across threads *and* processes."""
    conn = _connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        record = _read(conn, token)
        if not record:
            count = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
            if count >= _MAX_TOKENS:
                conn.execute(
                    "DELETE FROM records WHERE token IN"
                    " (SELECT token FROM records ORDER BY updated_at ASC"
                    "  LIMIT ?)",
                    (max(1, count - _MAX_TOKENS + 1),),
                )
        fn(record)
        conn.execute(
            "INSERT OR REPLACE INTO records (token, data, updated_at)"
            " VALUES (?, ?, ?)",
            (token, json.dumps(record, ensure_ascii=False), time.time()),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_record(token: str) -> dict:
    if not token:
        return {}
    conn = _connect()
    try:
        return _read(conn, token)
    finally:
        conn.close()


def set_consent(token: str) -> None:
    if not token:
        return

    def apply(record: dict) -> None:
        record["consent"] = "1"

    _mutate(token, apply)


def has_consent(token: str) -> bool:
    return get_record(token).get("consent") == "1"


def get_messages(token: str) -> list[dict]:
    messages = get_record(token).get("messages")
    return messages if isinstance(messages, list) else []


def save_messages(token: str, messages: list[dict]) -> None:
    if not token:
        return

    def apply(record: dict) -> None:
        record["messages"] = messages[-_MAX_MESSAGES:]

    _mutate(token, apply)


_MAX_CAPTURES = 16


def get_captures(token: str) -> list[dict]:
    captures = get_record(token).get("captures")
    return captures if isinstance(captures, list) else []


def save_captures(token: str, captures: list[dict]) -> None:
    """Persist sanitized capture dicts; keeps the most recent entries."""
    if not token:
        return
    clean = [c for c in captures if isinstance(c, dict)]

    def apply(record: dict) -> None:
        record["captures"] = clean[-_MAX_CAPTURES:]

    _mutate(token, apply)


_MAX_SAMPLES = 200
_MAX_FEATURES_PER_SAMPLE = 24


def get_feature_samples(token: str) -> list[dict]:
    samples = get_record(token).get("feature_samples")
    return samples if isinstance(samples, list) else []


def append_feature_sample(token: str, sample: dict) -> None:
    """Append one numeric feature sample; keeps the most recent entries."""
    if not token or not isinstance(sample, dict) or not sample:
        return
    clean = {
        key: float(value)
        for key, value in list(sample.items())[:_MAX_FEATURES_PER_SAMPLE]
        if isinstance(value, (int, float)) and not isinstance(value, bool)
    }
    if not clean:
        return
    if not isinstance(clean.get("ts"), (int, float)):
        clean["ts"] = time.time()

    def apply(record: dict) -> None:
        samples = record.get("feature_samples")
        if not isinstance(samples, list):
            samples = []
        samples.append(clean)
        record["feature_samples"] = samples[-_MAX_SAMPLES:]

    _mutate(token, apply)


def get_settings(token: str) -> dict:
    settings = get_record(token).get("settings")
    return settings if isinstance(settings, dict) else {}


def save_settings(token: str, settings: dict) -> None:
    """Persist small user preferences (e.g. accessibility options)."""
    if not token or not isinstance(settings, dict):
        return
    clean = {
        str(key)[:40]: value
        for key, value in list(settings.items())[:20]
        if isinstance(value, (str, int, float, bool)) or value is None
    }

    def apply(record: dict) -> None:
        record["settings"] = clean

    _mutate(token, apply)


def save_extra(token: str, key: str, value) -> None:
    """Persist a small JSON-serializable blob (report, notes) per token."""
    if not token or not isinstance(key, str) or not key:
        return
    try:
        blob = json.loads(json.dumps(value, ensure_ascii=False))
    except (TypeError, ValueError):
        return

    def apply(record: dict) -> None:
        extras = record.get("extras")
        if not isinstance(extras, dict):
            extras = {}
        extras[key] = blob
        record["extras"] = extras

    _mutate(token, apply)


def get_extra(token: str, key: str):
    record = get_record(token)
    extras = record.get("extras")
    if isinstance(extras, dict):
        return extras.get(key)
    return None


def clear_observational_data(token: str) -> None:
    """Wipe messages, captures, feature samples, reports and notes — but
    keep consent and settings so the visitor can keep using the app."""
    if not token:
        return

    def apply(record: dict) -> None:
        for key in ("messages", "captures", "feature_samples", "extras"):
            record.pop(key, None)

    _mutate(token, apply)


def clear_token(token: str) -> None:
    if not token:
        return
    conn = _connect()
    try:
        with conn:
            conn.execute("DELETE FROM records WHERE token = ?", (token,))
    finally:
        conn.close()
