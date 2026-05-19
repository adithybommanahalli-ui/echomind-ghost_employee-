import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.database.mongo import create_indexes
from app.routes import (
    analytics,
    auth,
    employees,
    incidents,
    memory,
    query,
    settings as settings_routes,
)
from app.utils.errors import register_exception_handlers

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        settings.validate_required()
    except ValueError as e:
        logger.warning("Startup validation: %s (demo mode may use fallbacks)", e)
    await create_indexes()
    yield


app = FastAPI(title="EchoMind API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(query.router, prefix="/api", tags=["Query"])
app.include_router(incidents.router, prefix="/api", tags=["Incidents"])
app.include_router(employees.router, prefix="/api", tags=["Employees"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(memory.router, prefix="/api", tags=["Memory"])
app.include_router(settings_routes.router, prefix="/api", tags=["Settings"])

register_exception_handlers(app)


@app.get("/api/health")
async def health():
    return {
        "success": True,
        "message": "EchoMind API running",
        "data": {"status": "ok", "memoryStatus": "active"},
        "metadata": {},
    }
