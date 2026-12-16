from __future__ import annotations

from app.core.utils import utc_now
from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime
from sqlalchemy import Index, UniqueConstraint
from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel

class CollectorState(SQLModel, table=True):
    """État de progression du collecteur."""

    __tablename__ = "collector_states"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
    )

    honeypot_id: UUID = Field(
        foreign_key="honeypots.id",
        ondelete="CASCADE",
        sa_type=Uuid(as_uuid=True),
        unique=True,
    )

    file_path: str = Field(max_length=1024)

    file_offset: int = Field(default=0, ge=0)

    updated_at: datetime = Field(
        default_factory=utc_now,
        sa_type=DateTime(timezone=True),
    )