from sqlmodel import SQLModel, create_engine

# from core.config import DATABASE_URL
from app.core.config import DATABASE_URL

# Import nécessaire pour enregistrer les modèles
from app import models

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

def init_db():
    SQLModel.metadata.create_all(engine)