from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.database import engine
from app.models import Base
from app.routers import auth, contacts, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan manager. Runs startup and shutdown events.
    Creates database tables on startup.
    """
    # Create tables (in dev; use Alembic in production)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Contacts REST API",
    description="REST API для зберігання та управління контактами з аутентифікацією, JWT, верифікацією email та Cloudinary.",
    version="2.0.0",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Rate-limit error handler (slowapi) ────────────────────────────────
app.state.limiter = users.limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Routers ───────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(contacts.router)


@app.get("/", tags=["root"])
def root():
    """
    Root API endpoint returning basic system running status.

    :return: A dictionary confirming system state.
    :rtype: dict
    """
    return {"message": "Contacts REST API is running"}
