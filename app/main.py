from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.models import Interaction, Location, TelemetryLog


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="GEMINAR Backend",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
async def read_root():
    return {
        "message": "GEMINAR backend online",
        "resources": ["locations", "telemetry_logs", "interactions"],
    }
