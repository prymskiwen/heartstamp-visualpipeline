from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.routers.endpoints import router
from app.core.config import settings
from app.core.exceptions import PipelineBaseException
import logging

import logging
from contextlib import asynccontextmanager
from app.core.database import engine, Base

# Set up structured JSON logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend services for Local AI Document & Image Processing",
    version=settings.VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS, 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(PipelineBaseException)
async def pipeline_exception_handler(request: Request, exc: PipelineBaseException):
    logger.error(f"Pipeline Error on {request.url.path}: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "error_code": exc.__class__.__name__},
    )

app.include_router(router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["System"])
async def check_health():
    return {
        "status": "healthy", 
        "version": settings.VERSION,
        "services": {
            "api": "online"
        }
    }