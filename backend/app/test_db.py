from sqlalchemy import text
from models import engine

with engine.connect() as connection:
    result = connection.execute(text("SELECT version()"))
    print(result.scalar())

print("Connexion PostgreSQL réussie !")