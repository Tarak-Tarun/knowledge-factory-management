from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base
from app.models import models  # noqa: F401  -- ensure models are imported
from app.api import auth, users, batches, plans, intern_flow, dashboards, v2, tracks, partners, placements, assessment

app = FastAPI(title="Knowledge Factory API", version="1.0.0")

_origins = [settings.FRONTEND_URL, "http://localhost:5173"]
# Support multiple frontend URLs (space-separated) for flexibility
if " " in settings.FRONTEND_URL:
    _origins = settings.FRONTEND_URL.split() + ["http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # Auto-create tables in dev. Use Alembic migrations in production.
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok", "env": settings.ENVIRONMENT}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(batches.router)
app.include_router(plans.router)
app.include_router(tracks.router)
app.include_router(partners.router)
app.include_router(placements.router)
app.include_router(intern_flow.router)
app.include_router(dashboards.router)
app.include_router(v2.router)
app.include_router(assessment.router)
