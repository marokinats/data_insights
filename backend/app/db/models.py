"""SQLAlchemy ORM models."""

import uuid
from datetime import datetime

from sqlalchemy import TIMESTAMP, Boolean, ForeignKey, Integer, SmallInteger, Text, func
from sqlalchemy.dialects.postgresql import BYTEA, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AnalysisSession(Base):
    __tablename__ = "analysis_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    original_filename: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    series_count: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    total_rows: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_csv: Mapped[bytes] = mapped_column(BYTEA, nullable=False)
    series_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    statistics_data: Mapped[dict] = mapped_column(JSONB, nullable=False)

    chart_configs: Mapped[list["ChartConfig"]] = relationship(back_populates="session", cascade="all, delete-orphan")
    ai_insights: Mapped[list["AiInsight"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class ChartConfig(Base):
    __tablename__ = "chart_configs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("analysis_sessions.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    chart_type: Mapped[str] = mapped_column(Text, nullable=False, default="line")
    show_legend: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    show_defined_points: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_p10: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_p50: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_p90: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    series_config: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    session: Mapped["AnalysisSession"] = relationship(back_populates="chart_configs")


class AiInsight(Base):
    __tablename__ = "ai_insights"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("analysis_sessions.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    insight_type: Mapped[str] = mapped_column(Text, nullable=False)
    prompt_sent: Mapped[str] = mapped_column(Text, nullable=False)
    insight_text: Mapped[str] = mapped_column(Text, nullable=False)
    input_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cache_read_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model_used: Mapped[str] = mapped_column(Text, nullable=False)

    session: Mapped["AnalysisSession"] = relationship(back_populates="ai_insights")
