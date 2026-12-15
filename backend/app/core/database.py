from sqlmodel import create_engine

from app.core.config import DATABASE_URL

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL n'est pas configurée.")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)