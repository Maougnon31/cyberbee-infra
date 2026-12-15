from __future__ import annotations

from app.core.utils import utc_now
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4
from sqlalchemy import DateTime
from sqlalchemy import UniqueConstraint
from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel, create_engine


class Honeypot(SQLModel, table=True):
    """Configuration d'un honeypot surveillé."""

    __tablename__ = "honeypots"
    __table_args__ = (
        UniqueConstraint("name", name="uq_honeypots_name"),
        UniqueConstraint("ip_address", name="uq_honeypots_ip_address"),
    )

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
        description="Identifiant unique du honeypot.",
    )
    name: str = Field(max_length=255, index=True, description="Nom lisible du honeypot.")
    hostname: str = Field(max_length=255, description="Nom d'hôte simulé.")
    ip_address: str = Field(max_length=45, description="Adresse IPv4 ou IPv6 du honeypot.")
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_type=DateTime(timezone=True),
        description="Date de création de l'enregistrement.",
    )
    sensor_id: str = Field(
        max_length=255,
        unique=True,
        description="Identifiant du capteur Cowrie.",
    )
