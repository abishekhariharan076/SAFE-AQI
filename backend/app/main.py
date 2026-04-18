"""
FastAPI Backend for IQAir-integrated Air Quality Alert & Filtration System
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes import router as api_router


def create_app() -> FastAPI:
    """Application factory for creating FastAPI app instance."""

    app = FastAPI(
        title="Air Quality Alert System API",
        description="Real-time AQI monitoring, prediction, and automated alert system",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )

    # Configure CORS for frontend communication
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(api_router, prefix="/api/v1")

    @app.get("/health")
    async def health_check():
        """Health check endpoint for deployment monitoring."""
        return {"status": "healthy", "service": "air-quality-backend"}

    return app


app = create_app()


@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup."""
    print(f"Starting {app.title} v{app.version}")
    # TODO: Initialize database connection
    # TODO: Start background AQI data fetcher
