import json
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.services.advertisement_pipeline import AdvertisementPipeline
from app.utils.image_validator import validate_image


router = APIRouter(prefix="/api/v1/advertisements", tags=["Advertisements"])


@router.post("/generate")
async def generate_advertisement(
    image: UploadFile = File(...),
    category: str = Form(...),
    category_description: str = Form(""),
    gender: str = Form(""),
    product_name: str = Form(""),
    product_description: str = Form(""),
    brand_identity: str = Form("{}"),
    additional_instructions: str = Form(""),
    upscale: str = Form("false"),
):
    try:
        image_bytes = await image.read()
        validate_image(image_bytes, settings.MAX_IMAGE_SIZE)
        if gender and gender not in {"male", "female", "unisex", "not_applicable"}:
            raise HTTPException(status_code=400, detail="Invalid gender value.")

        try:
            identity = json.loads(brand_identity or "{}")
        except json.JSONDecodeError as error:
            raise HTTPException(status_code=400, detail="brand_identity must be valid JSON.") from error
        if not isinstance(identity, dict):
            raise HTTPException(status_code=400, detail="brand_identity must be a JSON object.")

        normalized_upscale = upscale.lower() in {"true", "1", "yes", "on"}
        pipeline = AdvertisementPipeline()
        result = await run_in_threadpool(
            pipeline.generate,
            image_bytes,
            category.strip(),
            gender.strip(),
            category_description.strip(),
            product_name.strip(),
            product_description.strip(),
            identity,
            additional_instructions.strip(),
            normalized_upscale,
        )
        return {"success": True, "message": "Advertisement generated successfully", "data": result}
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Advertisement generation failed: {error}",
        ) from error
