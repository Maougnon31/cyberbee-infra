from contextlib import asynccontextmanager

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Les migrations de la base sont gérées par Alembic.
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def root():
    return {"message": "CyberBee API"}