"""Modèles SQLModel et configuration PostgreSQL de la base CyberBee.

Le schéma enregistre les honeypots, les sessions observées, les événements
Cowrie bruts et les détails structurés associés (tentatives de connexion,
commandes et téléchargements).
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4
from dotenv import load_dotenv

from sqlalchemy import JSON, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import Uuid
from sqlmodel import Field, SQLModel, create_engine


def utc_now() -> datetime:
    """Retourne une date UTC compatible avec les colonnes ``TIMESTAMP``."""
    return datetime.now(timezone.utc)

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL n'est pas configurée")

engine_kwargs: dict[str, Any] = {"pool_pre_ping": True}
# if DATABASE_URL.startswith("sqlite"):
#     engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, **engine_kwargs)













# def init_db() -> None:
#     """Crée les tables CyberBee absentes."""
#     SQLModel.metadata.create_all(engine)
