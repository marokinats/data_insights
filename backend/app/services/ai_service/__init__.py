"""AI insight service using Groq API."""

from __future__ import annotations

import uuid
from typing import Any

from groq import AsyncGroq
from sqlalchemy import select

from app.core.config import settings
from app.db.models import AiInsight, AnalysisSession
from app.db.session import AsyncSessionLocal

MODEL = settings.LLM_MODEL

SYSTEM_PROMPT = """\
You are an expert petroleum engineer and reservoir analyst specialising in \
production data interpretation. You analyse time-series production data from \
oil and gas wells, including pressure vs time, rate vs time, and cumulative \
production profiles.

When interpreting data you:
- Identify production decline trends (exponential, hyperbolic, harmonic)
- Recognise typical production behaviours: flush production, boundary-dominated
  flow, artificial lift changes, shut-in periods (visible as gaps in data)
- Interpret P10/P50/P90 spread: a wide spread signals high well-to-well
  variability; a narrow spread indicates consistent performance
- Flag wells that deviate significantly from the P50
- Use industry-standard terminology (Mscfd, psia, GOR, etc.)

Write 150-250 words, technically precise, in coherent prose (no bullet points).
Do not speculate beyond what the data shows.\
"""


def _build_user_message(session: AnalysisSession) -> str:
    series_data: list[dict[str, Any]] = list(session.series_data or [])
    stats: dict[str, Any] = session.statistics_data or {}

    lines: list[str] = [
        f"File: {session.original_filename}",
        f"Wells/series: {session.series_count}",
        "",
        "Series summary:",
    ]

    for s in series_data:
        name = s.get("name", "?")
        x = s.get("x_values") or []
        y_raw = s.get("y_values") or []
        y = [v for v in y_raw if v is not None]
        n = len(x)
        x_range = f"{min(x):.1f}–{max(x):.1f}" if x else "n/a"
        y_range = f"{min(y):.1f}–{max(y):.1f}" if y else "n/a"
        lines.append(f"  - {name}: {n} pts, X {x_range}, Y {y_range}")

    if stats:
        lines += ["", "P10/P50/P90 statistics at key time points:"]
        for stat_key in ("p10", "p50", "p90"):
            val = stats.get(stat_key)
            if val and len(val) == 2 and val[0]:
                xs, ys = val[0], val[1]
                idxs = [0, len(xs) // 2, -1]
                points = ", ".join(f"t={xs[i]:.0f}→{ys[i]:.1f}" for i in idxs if ys[i] is not None)
                lines.append(f"  {stat_key.upper()}: {points}")

    lines += ["", "Provide a production summary interpretation."]
    return "\n".join(lines)


async def get_insight(session_id: str) -> dict[str, Any]:
    """Return AI analysis for a session, using DB cache when available."""
    insight_type = "production_summary"
    session_uuid = uuid.UUID(session_id)

    async with AsyncSessionLocal() as db:
        cached = await db.execute(
            select(AiInsight).where(
                AiInsight.session_id == session_uuid,
                AiInsight.insight_type == insight_type,
            )
        )
        row = cached.scalar_one_or_none()
        if row is not None:
            return {
                "insight_type": row.insight_type,
                "insight_text": row.insight_text,
                "cached": True,
                "model": row.model_used,
            }

        session = await db.get(AnalysisSession, session_uuid)
        if session is None or session.deleted_at is not None:
            raise ValueError(f"Session {session_id} not found")

        prompt = _build_user_message(session)

    client = AsyncGroq(api_key=settings.LLM_API_KEY)
    response = await client.chat.completions.create(
        model=MODEL,
        max_tokens=512,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    insight_text = response.choices[0].message.content or ""
    usage = response.usage

    async with AsyncSessionLocal() as db:
        db.add(
            AiInsight(
                session_id=session_uuid,
                insight_type=insight_type,
                prompt_sent=prompt,
                insight_text=insight_text,
                input_tokens=getattr(usage, "prompt_tokens", None),
                output_tokens=getattr(usage, "completion_tokens", None),
                cache_read_tokens=None,
                model_used=MODEL,
            )
        )
        await db.commit()

    return {
        "insight_type": insight_type,
        "insight_text": insight_text,
        "cached": False,
        "model": MODEL,
    }
