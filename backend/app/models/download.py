from __future__ import annotations

from uuid import UUID, uuid4
from dotenv import load_dotenv

from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel


class Download(SQLModel, table=True):
    """Fichier téléchargé depuis ou vers l'environnement du honeypot."""

    __tablename__ = "downloads"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
        description="Identifiant unique du téléchargement.",
    )
    event_id: UUID = Field(
        foreign_key="events.id",
        ondelete="CASCADE",
        sa_type=Uuid(as_uuid=True),
        unique=True,
        index=True,
        description="Événement Cowrie ayant enregistré le téléchargement.",
    )
    url: str = Field(description="URL ou source du fichier.")
    filename: str | None = Field(
        default=None,
        max_length=1024,
        description="Nom de fichier associé, si disponible.",
    )
    sha256: str | None = Field(
        default=None,
        max_length=64,
        index=True,
        description="Empreinte SHA-256 du fichier, si disponible.",
    )
