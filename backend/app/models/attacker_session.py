from __future__ import annotations

from app.core.utils import utc_now
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Index, UniqueConstraint
from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel

class AttackerSession(SQLModel, table=True):
    """Session réseau ouverte par une source distante sur un honeypot."""

    __tablename__ = "attacker_sessions"
    __table_args__ = (
        UniqueConstraint("honeypot_id", "cowrie_session_id", name="uq_attacker_session"),
        Index("ix_attacker_sessions_source_ip", "source_ip"),
    )

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
        description="Identifiant unique interne de la session.",
    )
    honeypot_id: UUID = Field(
        foreign_key="honeypots.id",
        ondelete="CASCADE",
        sa_type=Uuid(as_uuid=True),
        index=True,
        description="Honeypot sur lequel la session a été ouverte.",
    )
    cowrie_session_id: str = Field(
        max_length=255,
        index=True,
        description="Identifiant de session fourni par Cowrie.",
    )
    source_ip: str = Field(
        max_length=45,
        description="Adresse IP source de l'attaquant.",
    )
    started_at: datetime = Field(
        default_factory=utc_now,
        description="Début de la session.",
    )
    ended_at: datetime | None = Field(
        default=None,
        description="Fin de la session; NULL tant qu'elle est active.",
    )

