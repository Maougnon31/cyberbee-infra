from __future__ import annotations

from app.core.utils import utc_now
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import JSON, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel

class Event(SQLModel, table=True):
    """Événement brut collecté depuis les journaux du honeypot."""

    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_type_occurred", "event_type", "occurred_at"),
        Index("ix_events_session_occurred", "session_id", "occurred_at"),
    )

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
        description="Identifiant unique de l'événement.",
    )
    honeypot_id: UUID = Field(
        foreign_key="honeypots.id",
        ondelete="CASCADE",
        sa_type=Uuid(as_uuid=True),
        index=True,
        description="Honeypot ayant généré l'événement.",
    )
    session_id: UUID | None = Field(
        default=None,
        foreign_key="attacker_sessions.id",
        ondelete="SET NULL",
        sa_type=Uuid(as_uuid=True),
        index=True,
        description="Session à laquelle appartient l'événement.",
    )
    event_type: str = Field(
        max_length=255,
        index=True,
        description="Identifiant Cowrie, par exemple cowrie.command.input.",
    )
    occurred_at: datetime = Field(
        default_factory=utc_now,
        description="Date UTC de l'événement.",
    )
    raw_payload: dict[str, Any] = Field(
        sa_type=JSON().with_variant(JSONB, "postgresql"),
        description="Objet JSON brut issu du journal, conservé pour audit.",
    )
