from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel

class LoginAttempt(SQLModel, table=True):
    """Détail d'une tentative d'authentification liée à un événement."""

    __tablename__ = "login_attempts"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        sa_type=Uuid(as_uuid=True),
        description="Identifiant unique de la tentative.",
    )
    event_id: UUID = Field(
        foreign_key="events.id",
        ondelete="CASCADE",
        sa_type=Uuid(as_uuid=True),
        unique=True,
        index=True,
        description="Événement source contenant les données de connexion.",
    )
    username: str | None = Field(max_length=255, default=None, description="Nom d'utilisateur essayé.")
    password_fingerprint: str | None = Field(
        max_length=255,
        default=None,
        description="Empreinte HMAC/SHA-256 du mot de passe; ne stocke pas le secret.",
    )
    auth_method: str | None = Field(
        default=None,
        max_length=50,
        description="Méthode d'authentification : password ou public_key.",
    )
    success: bool = Field(description="Indique si l'authentification a réussi.")
