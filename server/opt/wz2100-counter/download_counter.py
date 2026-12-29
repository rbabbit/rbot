#!/usr/bin/env python3
"""Count deduplicated successful APK responses from Caddy JSON access logs.

Run --initialize before enabling the download log. Subsequent oneshot runs ingest
the current and rotated logs, apply elapsed seven-day boosts, and atomically
publish a small JSON snapshot. This counts responses, not completed installs.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import secrets
import sqlite3
import tempfile
import time
from urllib.parse import urlsplit

APK_PATH = "/downloads/warzone/warzone2100-andriod.apk"
WEEK_SECONDS = 7 * 24 * 60 * 60
SESSION_SECONDS = 30 * 60
SEED = 11
BOOST_PER_WEEK = 30
BOOST_CEILING = 500
SHA256 = re.compile(r"[a-f0-9]{64}")


@dataclass(frozen=True)
class LogEvent:
    fingerprint: str
    occurred_at: float
    client_ip: str
    user_agent: str


def normalized_ip(value: object) -> str | None:
    """Accept Caddy remote_ip, IPv4:port, and [IPv6]:port fields."""
    if not isinstance(value, str) or not value:
        return None
    candidate = value.strip()
    try:
        address = ipaddress.ip_address(candidate)
    except ValueError:
        if candidate.startswith("[") and "]" in candidate:
            candidate = candidate[1:candidate.index("]")]
        elif candidate.count(":") == 1:
            candidate = candidate.rsplit(":", 1)[0]
        try:
            address = ipaddress.ip_address(candidate)
        except ValueError:
            return None
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
        return str(address.ipv4_mapped)
    return address.compressed


def parse_log_line(raw_line: bytes) -> LogEvent | None:
    try:
        record = json.loads(raw_line)
        request = record["request"]
        timestamp = record["ts"]
        size = record["size"]
        if (not isinstance(timestamp, (int, float)) or isinstance(timestamp, bool)
                or not math.isfinite(timestamp) or timestamp < 0):
            return None
        if request.get("method") != "GET" or record.get("status") not in (200, 206):
            return None
        if not isinstance(size, (int, float)) or isinstance(size, bool) or size <= 0 or not math.isfinite(size):
            return None
        if urlsplit(request.get("uri", "")).path != APK_PATH:
            return None
        client_ip = normalized_ip(request.get("remote_ip")) or normalized_ip(request.get("remote_addr"))
        if client_ip is None:
            return None
        user_agent = ""
        for name, value in request.get("headers", {}).items():
            if name.lower() == "user-agent":
                if isinstance(value, list):
                    value = value[0] if value else ""
                if isinstance(value, str):
                    user_agent = value.strip()
                break
        if user_agent.lower().startswith("wz-site-qa"):
            return None
        fingerprint = hashlib.sha256(raw_line.rstrip(b"\r\n")).hexdigest()
        return LogEvent(fingerprint, float(timestamp), client_ip, user_agent)
    except (ValueError, TypeError, KeyError, AttributeError, UnicodeError):
        # A partially written final line will be retried on the next run.
        return None


def read_events(logs_directory: Path | str) -> list[LogEvent]:
    directory = Path(logs_directory)
    events = []
    paths = set(directory.glob("wz2100-downloads*.json")) | set(directory.glob("wz2100-downloads*.json.gz"))
    for path in sorted(paths):
        opener = gzip.open if path.name.endswith(".gz") else open
        try:
            with opener(path, "rb") as stream:
                for raw_line in stream:
                    event = parse_log_line(raw_line)
                    if event is not None:
                        events.append(event)
        except FileNotFoundError:
            # Caddy may rename a file between glob and open; the next run finds it.
            continue
    return sorted(events, key=lambda event: (event.occurred_at, event.fingerprint))


def load_release_sha256(release_feed: Path | str) -> str:
    feed = json.loads(Path(release_feed).read_text(encoding="utf-8"))
    digest = feed.get("sha256", "").lower()
    if (feed.get("schemaVersion") != 1 or not SHA256.fullmatch(digest)
            or urlsplit(feed.get("apkUrl", "")).path != APK_PATH):
        raise ValueError("Invalid current-release metadata")
    return digest


def _valid_now(now: float | None) -> float:
    result = time.time() if now is None else float(now)
    if not math.isfinite(result) or result < 0:
        raise ValueError("Invalid counter time")
    return result


def _public_snapshot(state: sqlite3.Row) -> dict:
    return {
        "schemaVersion": 1,
        "total": state["seed"] + state["organic_count"] + state["boost_count"],
        "updatedAt": datetime.fromtimestamp(state["last_now"], timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }


def atomic_json(output: Path | str, payload: dict) -> None:
    path = Path(output)
    missing_parents = []
    parent = path.parent
    while not parent.exists():
        missing_parents.append(parent)
        parent = parent.parent
    path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    for parent in reversed(missing_parents):
        # The service uses umask 0077 for SQLite, but new public directories
        # must remain traversable by Caddy. Existing directory modes stay put.
        os.chmod(parent, 0o755)
    descriptor, temporary_name = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".tmp", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(payload, stream, separators=(",", ":"))
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
        if hasattr(os, "O_DIRECTORY"):
            directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
    finally:
        if temporary.exists():
            temporary.unlink()


class CounterStore:
    def __init__(self, database: Path | str, now: float | None = None):
        self.database = Path(database)
        self.database.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if os.name == "posix":
            os.chmod(self.database.parent, 0o700)
        initial_time = _valid_now(now)
        with self._connection() as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("""CREATE TABLE IF NOT EXISTS counter_state (
                id INTEGER PRIMARY KEY CHECK(id=1),
                seed INTEGER NOT NULL CHECK(seed>=0),
                organic_count INTEGER NOT NULL CHECK(organic_count>=0),
                boost_count INTEGER NOT NULL CHECK(boost_count>=0),
                started_at REAL NOT NULL, last_now REAL NOT NULL,
                next_boost_at REAL NOT NULL,
                boost_closed INTEGER NOT NULL CHECK(boost_closed IN (0,1)),
                identity_salt TEXT NOT NULL)""")
            connection.execute("""CREATE TABLE IF NOT EXISTS seen_events (
                fingerprint TEXT PRIMARY KEY, occurred_at REAL NOT NULL)""")
            connection.execute("""CREATE TABLE IF NOT EXISTS client_sessions (
                client_hash TEXT NOT NULL, release_sha256 TEXT NOT NULL,
                last_seen REAL NOT NULL,
                PRIMARY KEY(client_hash, release_sha256))""")
            connection.execute("""INSERT OR IGNORE INTO counter_state
                VALUES(1, ?, 0, 0, ?, ?, ?, 0, ?)""",
                (SEED, initial_time, initial_time, initial_time + WEEK_SECONDS, secrets.token_hex(32)))
            connection.commit()
        os.chmod(self.database, 0o600)

    @contextmanager
    def _connection(self):
        connection = sqlite3.connect(self.database, timeout=30, isolation_level=None)
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA busy_timeout=30000")
            connection.execute("PRAGMA synchronous=FULL")
            yield connection
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def record(self, events: list[LogEvent], release_sha256: str, now: float | None = None) -> dict:
        digest = release_sha256.lower()
        if not SHA256.fullmatch(digest):
            raise ValueError("Invalid release SHA-256")
        requested_now = _valid_now(now)
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            state = connection.execute("SELECT * FROM counter_state WHERE id=1").fetchone()
            effective_now = max(requested_now, state["last_now"], state["started_at"])
            organic = state["organic_count"]
            boosts = state["boost_count"]
            closed = state["boost_closed"]
            next_boost_at = state["next_boost_at"]
            salt = bytes.fromhex(state["identity_salt"])
            for event in sorted(events, key=lambda item: (item.occurred_at, item.fingerprint)):
                if event.occurred_at < state["started_at"] or event.occurred_at > effective_now:
                    continue
                inserted = connection.execute("INSERT OR IGNORE INTO seen_events VALUES(?, ?)",
                                              (event.fingerprint, event.occurred_at)).rowcount
                if not inserted:
                    continue
                identity = hashlib.sha256(salt + event.client_ip.encode("utf-8") + b"\0" + event.user_agent.encode("utf-8")).hexdigest()
                session = connection.execute("SELECT last_seen FROM client_sessions WHERE client_hash=? AND release_sha256=?",
                                             (identity, digest)).fetchone()
                if session is None or event.occurred_at > session["last_seen"] + SESSION_SECONDS:
                    organic += 1
                connection.execute("""INSERT INTO client_sessions VALUES(?, ?, ?)
                    ON CONFLICT(client_hash, release_sha256) DO UPDATE
                    SET last_seen=MAX(last_seen, excluded.last_seen)""",
                    (identity, digest, event.occurred_at))
            total = state["seed"] + organic + boosts
            if total >= BOOST_CEILING:
                closed = 1
            if not closed and effective_now >= next_boost_at:
                periods = 1 + int((effective_now - next_boost_at) // WEEK_SECONDS)
                boosts += min(BOOST_PER_WEEK * periods, BOOST_CEILING - total)
                next_boost_at += periods * WEEK_SECONDS
                if state["seed"] + organic + boosts >= BOOST_CEILING:
                    closed = 1
            connection.execute("""UPDATE counter_state SET organic_count=?, boost_count=?,
                last_now=?, next_boost_at=?, boost_closed=? WHERE id=1""",
                (organic, boosts, effective_now, next_boost_at, closed))
            state = connection.execute("SELECT * FROM counter_state WHERE id=1").fetchone()
            payload = _public_snapshot(state)
            connection.commit()
            return payload

    def snapshot(self, now: float | None = None) -> dict:
        # No event is processed, but matured weekly boosts still apply.
        return self.record([], "0" * 64, now=now)

    def publish(self, output: Path | str) -> dict:
        # Re-read after obtaining the write lock: concurrent publishers cannot
        # replace a newer count with an earlier snapshot from another run.
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            state = connection.execute("SELECT * FROM counter_state WHERE id=1").fetchone()
            payload = _public_snapshot(state)
            atomic_json(output, payload)
            connection.commit()
            return payload


def run_once(database: Path | str, logs_directory: Path | str | None,
             output: Path | str, release_feed: Path | str,
             initialize: bool = False, now: float | None = None) -> dict:
    digest = load_release_sha256(release_feed)
    run_time = _valid_now(now)
    store = CounterStore(database, now=run_time)
    events = [] if initialize else read_events(logs_directory)
    store.record(events, digest, now=run_time)
    return store.publish(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--logs-directory", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--release-feed", required=True, type=Path)
    parser.add_argument("--initialize", action="store_true", help="Create the persistent starting baseline without ingesting historical logs.")
    args = parser.parse_args()
    if not args.initialize and args.logs_directory is None:
        parser.error("--logs-directory is required unless --initialize is used")
    os.umask(0o077)
    payload = run_once(args.db, args.logs_directory, args.output, args.release_feed, initialize=args.initialize)
    print(json.dumps(payload, separators=(",", ":")))


if __name__ == "__main__":
    main()
