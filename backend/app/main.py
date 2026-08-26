import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.routes.assessments import router as assessments_router
from app.routes.auth import router as auth_router
from app.routes.competency import router as competency_router
from app.routes.courses import router as courses_router
from app.routes.documents import router as documents_router
from app.routes.enrollments import router as enrollments_router
from app.routes.health import router as health_router
from app.routes.igot import router as igot_router
from app.routes.recommendations import router as recommendations_router
from app.routes.users import router as users_router
from app.services.seed import seed_competency_framework, seed_course_catalogue

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)
    async with AsyncSessionLocal() as session:
        try:
            await seed_competency_framework(session)
            await seed_course_catalogue(session)
            logger.info("Competency framework and course catalogue ready")
        except Exception:
            logger.exception("Competency seed skipped or failed")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "AI-enabled Skill Intelligence and Learning Platform "
        "for India's Official Statistical System."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(competency_router, prefix="/api/v1")
app.include_router(courses_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(enrollments_router, prefix="/api/v1")
app.include_router(assessments_router, prefix="/api/v1")
app.include_router(igot_router, prefix="/api/v1")
app.include_router(recommendations_router, prefix="/api/v1")


@app.get("/api/v1")
async def api_root():
    return {
        "message": "SIH AI Skill Intelligence Platform API",
        "version": settings.app_version,
        "status": "running",
    }
