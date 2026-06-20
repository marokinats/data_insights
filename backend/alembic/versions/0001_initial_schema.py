"""Initial schema: analysis_sessions, chart_configs, ai_insights"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import BYTEA, JSONB, UUID

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    op.create_table(
        "analysis_sessions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("original_filename", sa.Text, nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("series_count", sa.SmallInteger, nullable=False),
        sa.Column("total_rows", sa.Integer, nullable=False),
        sa.Column("raw_csv", BYTEA, nullable=False),
        sa.Column("series_data", JSONB, nullable=False),
        sa.Column("statistics_data", JSONB, nullable=False),
    )
    op.create_index(
        "idx_sessions_created_at",
        "analysis_sessions",
        ["created_at"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    op.create_table(
        "chart_configs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "session_id", UUID(as_uuid=True), sa.ForeignKey("analysis_sessions.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("chart_type", sa.Text, nullable=False, server_default="line"),
        sa.Column("show_legend", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("show_defined_points", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("show_p10", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("show_p50", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("show_p90", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("series_config", JSONB, nullable=True),
    )
    op.create_index("idx_chart_configs_session", "chart_configs", ["session_id", "created_at"])

    op.create_table(
        "ai_insights",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "session_id", UUID(as_uuid=True), sa.ForeignKey("analysis_sessions.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("insight_type", sa.Text, nullable=False),
        sa.Column("prompt_sent", sa.Text, nullable=False),
        sa.Column("insight_text", sa.Text, nullable=False),
        sa.Column("input_tokens", sa.Integer, nullable=True),
        sa.Column("output_tokens", sa.Integer, nullable=True),
        sa.Column("cache_read_tokens", sa.Integer, nullable=True),
        sa.Column("model_used", sa.Text, nullable=False),
        sa.UniqueConstraint("session_id", "insight_type", name="uq_ai_insights_session_type"),
    )
    op.create_index("idx_ai_insights_session", "ai_insights", ["session_id"])


def downgrade() -> None:
    op.drop_table("ai_insights")
    op.drop_table("chart_configs")
    op.drop_table("analysis_sessions")
