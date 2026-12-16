from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel

class Command(SQLModel, table=True):
    """Commande saisie pendant une session compromise."""

    __tablename__ = "commands"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
        description="Identifiant unique de la commande.",
    )
    event_id: UUID = Field(
        foreign_key="events.id",
        ondelete="CASCADE",
        sa_type=Uuid(as_uuid=True),
        unique=True,
        index=True,
        description="Événement Cowrie ayant enregistré la commande.",
    )
    command: str = Field(description="Texte exact de la commande exécutée.")
