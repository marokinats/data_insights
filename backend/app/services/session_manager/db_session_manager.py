"""Database-backed session manager."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select

from app.core.exceptions import SessionNotFoundError
from app.db.models import AnalysisSession
from app.db.session import AsyncSessionLocal
from app.services.session_manager.dto import Session

# Lifetime for the Session TypedDict's expires_at — not enforced by the DB,
# returned only for API compatibility with the status endpoint.
_VIRTUAL_TTL_DAYS = 365 * 100


class DatabaseSessionManager:
    """Session manager backed by PostgreSQL.

    Implements the same interface as SessionManager so all existing
    endpoints continue to work without modification (after adding await).
    """

    def __init__(self) -> None:
        # Holds filename (and raw_csv) between create_session and update_session_data
        # within a single upload request lifetime.
        self._pending: dict[str, dict[str, Any]] = {}

    def create_session(self, filename: str) -> str:
        session_id = str(uuid.uuid4())
        self._pending[session_id] = {"filename": filename}
        return session_id

    async def update_session_data(self, session_id: str, data: dict[str, Any]) -> None:
        pending = self._pending.pop(session_id, None)
        if pending is None:
            # Session was already committed — it is an update path
            async with AsyncSessionLocal() as db:
                row = await db.get(AnalysisSession, uuid.UUID(session_id))
                if row is None or row.deleted_at is not None:
                    raise SessionNotFoundError(session_id)
                row.series_data = data.get("series_list", [])
                row.statistics_data = data.get("statistics", {})
                await db.commit()
            return

        filename = pending["filename"]
        series_list = data.get("series_list", [])
        statistics = data.get("statistics", {})
        raw_csv: bytes = data.get("raw_csv", b"")
        series_count: int = data.get("series_count", len(series_list))
        total_rows: int = data.get("total_rows", 0)

        async with AsyncSessionLocal() as db:
            row = AnalysisSession(
                id=uuid.UUID(session_id),
                original_filename=filename,
                series_count=series_count,
                total_rows=total_rows,
                raw_csv=raw_csv,
                series_data=_sanitise_json(series_list),
                statistics_data=_serialise_statistics(statistics),
            )
            db.add(row)
            await db.commit()

    async def get_session(self, session_id: str) -> Session:
        # Check pending first (create_session called but update not yet done)
        if session_id in self._pending:
            raise SessionNotFoundError(session_id)

        async with AsyncSessionLocal() as db:
            row = await db.get(AnalysisSession, uuid.UUID(session_id))

        if row is None or row.deleted_at is not None:
            raise SessionNotFoundError(session_id)

        return _to_session_dict(row)

    async def delete_session(self, session_id: str) -> None:
        self._pending.pop(session_id, None)
        async with AsyncSessionLocal() as db:
            row = await db.get(AnalysisSession, uuid.UUID(session_id))
            if row and row.deleted_at is None:
                row.deleted_at = datetime.now(UTC)
                await db.commit()

    async def session_exists(self, session_id: str) -> bool:
        if session_id in self._pending:
            return False
        try:
            await self.get_session(session_id)
            return True
        except SessionNotFoundError:
            return False

    async def get_all_sessions(self) -> list[dict[str, Any]]:
        """Return lightweight session list for the history endpoint."""
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(
                    AnalysisSession.id,
                    AnalysisSession.original_filename,
                    AnalysisSession.created_at,
                    AnalysisSession.series_count,
                    AnalysisSession.total_rows,
                )
                .where(AnalysisSession.deleted_at.is_(None))
                .order_by(AnalysisSession.created_at.desc())
            )
            return [
                {
                    "session_id": str(row.id),
                    "original_filename": row.original_filename,
                    "created_at": row.created_at.isoformat(),
                    "series_count": row.series_count,
                    "total_rows": row.total_rows,
                }
                for row in result
            ]


def _sanitise_json(value: Any) -> Any:
    """Recursively replace NaN/Inf with None (JSONB rejects them)."""
    if isinstance(value, float):
        return None if (value != value or value == float("inf") or value == float("-inf")) else value
    if isinstance(value, dict):
        return {k: _sanitise_json(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_sanitise_json(v) for v in value]
    return value


def _serialise_statistics(stats: Any) -> dict[str, Any]:
    """Convert statistics dict (with possible tuples) to plain JSON-safe dict."""
    if not stats:
        return {}
    result = {}
    for key, value in stats.items():
        if isinstance(value, tuple):
            result[key] = list(value)
        else:
            result[key] = value
    return _sanitise_json(result)


def _to_session_dict(row: AnalysisSession) -> Session:
    now = datetime.now(UTC)
    return {
        "id": str(row.id),
        "filename": row.original_filename,
        "created_at": row.created_at,
        "expires_at": now + timedelta(days=_VIRTUAL_TTL_DAYS),
        "data": {
            "series_list": row.series_data,
            "statistics": row.statistics_data,
        },
    }
