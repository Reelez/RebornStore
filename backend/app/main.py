"""FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import payouts, refunds, profile
from app.core.config import settings

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(payouts.router)
app.include_router(refunds.router)
app.include_router(profile.router)


@app.get("/health")
async def health() -> dict[str, str]:
    """Liveness/readiness check used by Docker and CI."""
    return {"status": "ok"}
