from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.routes.image_routes import router as image_router
from app.api.routes.advertisement import router as advertisement_router
from app.core.config import settings

Path(settings.OUTPUT_DIR).mkdir(parents=True, exist_ok=True)


app = FastAPI(
    title="Fashion Advertising and Image API",
    description="Fashion image matching and AI product advertisement generation.",
    version="1.1.0",
)


app.include_router(image_router)
app.include_router(advertisement_router)
app.mount("/generated", StaticFiles(directory=settings.OUTPUT_DIR), name="generated")


@app.get("/")
def root():
    return {
        "message": "Image Similarity API is running",
        "status": "success",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }