import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from api import router
from config import AppConfig, ensure_directories

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    
    logger.info("Starting Multimodal AI Application")
    ensure_directories()
    
    yield
    
    logger.info("Shutting down Multimodal AI Application")

app = FastAPI(
    title="Multimodal AI Application",
    description="A Multimodal AI Application with text, image, audio, and video processing capabilities.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/", tags=["Root"])
async def root():
    
    return {
        "name": "Multimodal AI Application",
        "version": "1.0.0",
        "documentation": "/docs",
        "health": "/api/health"
    }

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "code": "E999",
            "message": "An unexpected error occurred",
            "details": {"type": type(exc).__name__}
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app:app",
        host=AppConfig.HOST,
        port=AppConfig.PORT,
        reload=AppConfig.DEBUG
    )
