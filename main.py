import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from loguru import logger

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import init_db
from app.api.v1.routers import foods, nutrition, meal_logs

# ====================== Lifespan ======================
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    yield
    logger.info("👋 Shutting down gracefully")


# ====================== Create FastAPI App ======================
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## 🥗 Nutrition Calculator API

A powerful API for calculating nutritional values from free-text meal descriptions in **Arabic and English**.

### Features
- 🤖 AI-powered parsing
- 🔍 Fuzzy search for foods
- 🍽️ Egyptian foods database
- 📊 Macro breakdown
- 📓 Meal logging
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ====================== Rate Limiter ======================
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# ====================== CORS Middleware ======================
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,   # أفضل طريقة (من الـ settings)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ====================== Logging ======================
os.makedirs("logs", exist_ok=True)
setup_logging()

# ====================== Routers ======================
API_V1 = "/api/v1"
app.include_router(foods.router, prefix=API_V1)
app.include_router(nutrition.router, prefix=API_V1)
app.include_router(meal_logs.router, prefix=API_V1)

# ====================== Health Check ======================
@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/", tags=["Root"], include_in_schema=False)
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME} 🥗",
        "docs": "/docs",
        "health": "/health",
        "version": settings.APP_VERSION,
    }


# ====================== Global Exception Handler ======================
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error", "type": type(exc).__name__},
    )