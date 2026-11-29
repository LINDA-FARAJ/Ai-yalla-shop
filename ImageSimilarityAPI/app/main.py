from fastapi import FastAPI

from app.routes.image_routes import router as image_router


app = FastAPI(
    title="Image Similarity API",
    description="AI-powered fashion image similarity search using Groq Vision.",
    version="1.0.0",
)


app.include_router(image_router)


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