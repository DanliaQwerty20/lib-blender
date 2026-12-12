from __future__ import annotations

import hashlib
import secrets
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS publications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    idempotency_key TEXT NOT NULL UNIQUE,
    platform TEXT NOT NULL CHECK (platform IN ('youtube', 'instagram')),
    video_path TEXT NOT NULL,
    media_token TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    tags_json TEXT NOT NULL DEFAULT '[]',
    publish_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued',
    attempts INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TEXT,
    external_id TEXT,
    external_url TEXT,
    last_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_publications_due
ON publications(status, publish_at, next_attempt_at);
"""


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class PublicationQueue:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.db_path, timeout=30)
        db.row_factory = sqlite3.Row
        return db

    def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.executescript(SCHEMA)

    def enqueue(
        self,
        *,
        platform: str,
        video_path: str,
        publish_at: datetime,
        title: str = "",
        description: str = "",
        tags: list[str] | None = None,
    ) -> int:
        if platform not in {"youtube", "instagram"}:
            raise ValueError(f"Unsupported publication platform: {platform}")
        normalized_time = publish_at.astimezone(timezone.utc).isoformat()
        raw_key = f"{platform}\n{video_path}\n{normalized_time}"
        idempotency_key = hashlib.sha256(raw_key.encode()).hexdigest()
        media_token = secrets.token_hex(24)
        timestamp = utc_now().isoformat()
        with closing(self.connect()) as db, db:
            db.execute(
                """
                INSERT OR IGNORE INTO publications
                (idempotency_key, platform, video_path, media_token, title,
                 description, tags_json, publish_at, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    idempotency_key,
                    platform,
                    video_path,
                    media_token,
                    title,
                    description,
                    json.dumps(tags or [], ensure_ascii=False),
                    normalized_time,
                    "queued",
                    timestamp,
                    timestamp,
                ),
            )
            row = db.execute(
                "SELECT id FROM publications WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()
        return int(row["id"])

    def claim_due(
        self,
        platform: str | None = None,
        *,
        before: datetime | None = None,
    ) -> dict[str, Any] | None:
        now = utc_now().isoformat()
        publish_before = (before or utc_now()).astimezone(timezone.utc).isoformat()
        stale = (utc_now() - timedelta(minutes=30)).isoformat()
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                """
                UPDATE publications
                SET status = 'failed', last_error = 'Проверьте канал после прерывания', updated_at = ?
                WHERE status = 'publishing' AND updated_at <= ?
                """,
                (now, stale),
            )
            row = db.execute(
                """
                SELECT * FROM publications
                WHERE status = 'queued'
                  AND platform IN ('youtube', 'instagram')
                  AND (? IS NULL OR platform = ?)
                  AND publish_at <= ?
                  AND (next_attempt_at IS NULL OR next_attempt_at <= ?)
                ORDER BY publish_at, id
                LIMIT 1
                """,
                (platform, platform, publish_before, now),
            ).fetchone()
            if row is None:
                db.commit()
                return None
            updated = db.execute(
                """
                UPDATE publications
                SET status = 'publishing', attempts = attempts + 1, updated_at = ?
                WHERE id = ? AND status = 'queued'
                """,
                (now, row["id"]),
            )
            db.commit()
        return dict(row) if updated.rowcount else None

    def complete(self, item_id: int, external_id: str, external_url: str, *, simulated: bool) -> None:
        status = "simulated" if simulated else "published"
        with closing(self.connect()) as db, db:
            db.execute(
                """
                UPDATE publications
                SET status = ?, external_id = ?, external_url = ?, last_error = NULL,
                    updated_at = ?
                WHERE id = ?
                """,
                (status, external_id, external_url, utc_now().isoformat(), item_id),
            )

    def fail(self, item_id: int, message: str) -> None:
        with closing(self.connect()) as db, db:
            db.execute(
                "UPDATE publications SET status = 'failed', last_error = ?, updated_at = ? WHERE id = ?",
                (message[:1000], utc_now().isoformat(), item_id),
            )

    def find_media(self, media_token: str) -> str | None:
        with closing(self.connect()) as db, db:
            row = db.execute(
                "SELECT video_path FROM publications WHERE media_token = ? AND platform = 'instagram' AND status = 'publishing'",
                (media_token,),
            ).fetchone()
        return str(row["video_path"]) if row else None

    def list_items(self, limit: int = 100) -> list[dict[str, Any]]:
        with closing(self.connect()) as db, db:
            rows = db.execute(
                """
                SELECT * FROM publications
                ORDER BY
                    CASE WHEN status IN ('queued', 'publishing') THEN 0 ELSE 1 END,
                    CASE WHEN status IN ('queued', 'publishing') THEN publish_at END ASC,
                    CASE WHEN status NOT IN ('queued', 'publishing') THEN publish_at END DESC,
                    id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def summary(self) -> dict[str, Any]:
        """Return non-sensitive queue telemetry for health checks and alerts."""
        now = utc_now().isoformat()
        with closing(self.connect()) as db, db:
            counts = {
                str(row["status"]): int(row["total"])
                for row in db.execute(
                    "SELECT status, COUNT(*) AS total FROM publications GROUP BY status"
                ).fetchall()
            }
            platform_counts: dict[str, dict[str, int]] = {}
            for row in db.execute(
                "SELECT platform, status, COUNT(*) AS total FROM publications GROUP BY platform, status"
            ).fetchall():
                platform_counts.setdefault(str(row["platform"]), {})[str(row["status"])] = int(row["total"])
            overdue = db.execute(
                """
                SELECT COUNT(*) AS total FROM publications
                WHERE status = 'queued' AND publish_at <= ?
                  AND (next_attempt_at IS NULL OR next_attempt_at <= ?)
                """,
                (now, now),
            ).fetchone()
            overdue_by_platform = {
                str(row["platform"]): int(row["total"])
                for row in db.execute(
                    """
                    SELECT platform, COUNT(*) AS total FROM publications
                    WHERE status = 'queued' AND publish_at <= ?
                      AND (next_attempt_at IS NULL OR next_attempt_at <= ?)
                    GROUP BY platform
                    """,
                    (now, now),
                ).fetchall()
            }
            latest_error = db.execute(
                """
                SELECT last_error FROM publications
                WHERE last_error IS NOT NULL AND last_error != ''
                ORDER BY updated_at DESC LIMIT 1
                """
            ).fetchone()
        return {
            "queued": counts.get("queued", 0),
            "publishing": counts.get("publishing", 0),
            "published": counts.get("published", 0),
            "simulated": counts.get("simulated", 0),
            "failed": counts.get("failed", 0),
            "overdue": int(overdue["total"]),
            "overdueByPlatform": overdue_by_platform,
            "lastError": str(latest_error["last_error"])[:300] if latest_error else "",
            "byPlatform": platform_counts,
        }

    def get_item(self, item_id: int) -> dict[str, Any] | None:
        with closing(self.connect()) as db, db:
            row = db.execute(
                "SELECT * FROM publications WHERE id = ?",
                (item_id,),
            ).fetchone()
        return dict(row) if row else None

    def retry(self, item_id: int) -> bool:
        with closing(self.connect()) as db, db:
            updated = db.execute(
                """
                UPDATE publications
                SET status = 'queued', attempts = 0, next_attempt_at = NULL,
                    last_error = NULL, updated_at = ?
                WHERE id = ? AND status IN ('failed', 'simulated')
                """,
                (utc_now().isoformat(), item_id),
            )
        return updated.rowcount > 0

    def reschedule(self, item_id: int, publish_at: datetime) -> bool:
        with closing(self.connect()) as db, db:
            updated = db.execute(
                """
                UPDATE publications
                SET publish_at = ?, status = 'queued', attempts = 0,
                    next_attempt_at = NULL, last_error = NULL, updated_at = ?
                WHERE id = ? AND status IN ('queued', 'failed', 'simulated')
                """,
                (publish_at.astimezone(timezone.utc).isoformat(), utc_now().isoformat(), item_id),
            )
        return updated.rowcount > 0
