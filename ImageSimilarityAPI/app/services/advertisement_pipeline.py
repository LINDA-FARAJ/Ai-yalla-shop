import time
from pathlib import Path
from uuid import uuid4

from app.core.config import settings
from app.services.groq_service import GroqService
from app.services.advertisement_renderer import AdvertisementRenderer
from app.services.cache_service import AdvertisementCache
from app.services.prompt_generator import merge_brand_identity
from app.utils.image_validator import validate_image


class AdvertisementPipeline:
    def __init__(self):
        self.groq = GroqService()
        self.renderer = AdvertisementRenderer()
        self.cache = AdvertisementCache(
            settings.CACHE_DIR,
            settings.CACHE_EXPIRATION_SECONDS,
        )
        Path(settings.OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        image_bytes: bytes,
        supplied_category: str,
        gender: str,
        category_description: str,
        product_name: str,
        product_description: str,
        brand_identity: dict,
        additional_instructions: str,
        upscale: bool,
    ) -> dict:
        started = time.perf_counter()
        mime_type, _ = validate_image(image_bytes, settings.MAX_IMAGE_SIZE)
        identity = merge_brand_identity(brand_identity)
        if not identity:
            identity = dict(settings.DEFAULT_BRAND_IDENTITY)

        key = self.cache.make_key(
            image_bytes,
            supplied_category,
            gender,
            category_description,
            product_name,
            product_description,
            identity,
            additional_instructions,
            upscale,
        )
        cached = self.cache.get(key)
        if cached:
            cached["processing_time_ms"] = int((time.perf_counter() - started) * 1000)
            cached.setdefault("warnings", []).insert(0, "Returned from cache.")
            return cached

        analysis = self.groq.analyze_image_bytes(
            image_bytes=image_bytes,
            mime_type=mime_type,
            supplied_category=supplied_category,
            gender=gender,
            category_description=category_description,
            product_name=product_name,
            product_description=product_description,
            brand_identity=identity,
            additional_instructions=additional_instructions,
            default_identity=settings.DEFAULT_BRAND_IDENTITY,
        )
        prompt = str(analysis.get("image_editing_prompt", "")).strip()
        if not prompt:
            raise RuntimeError("Groq did not generate an image editing prompt.")

        edited = self.renderer.render(
            image_bytes=image_bytes,
            category=supplied_category,
            product_name=product_name,
            analysis=analysis,
            brand_identity=identity,
        )
        validate_image(edited, settings.MAX_IMAGE_SIZE)
        warnings = []
        if upscale:
            warnings.append("Upscaling was skipped because no image upscaling provider is configured.")

        output_name = f"{uuid4().hex}.png"
        output_path = Path(settings.OUTPUT_DIR) / output_name
        output_path.write_bytes(edited)

        discrepancy = None
        detected_category = str(analysis.get("category", "")).strip()
        if detected_category and detected_category.casefold() != supplied_category.casefold():
            discrepancy = {
                "supplied_category": supplied_category,
                "detected_category": detected_category,
            }

        result = {
            "advertisement_image": f"/generated/{output_name}",
            "category": supplied_category,
            "detected_attributes": analysis,
            "category_discrepancy": discrepancy,
            "generated_prompt": prompt,
            "steps": {
                "groq_analysis": True,
                "image_editing": True,
                "upscaling": False,
            },
            "processing_time_ms": int((time.perf_counter() - started) * 1000),
            "warnings": warnings,
        }
        self.cache.put(key, edited, result)
        return result
