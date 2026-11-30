
import base64
import json
from typing import Any

from groq import Groq

from app.core.config import settings


class GroqService:

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. Check your .env file."
            )

        self.client = Groq(
            api_key=settings.GROQ_API_KEY,
            timeout=90.0,
            max_retries=2,
        )

    def analyze_image_bytes(
        self,
        image_bytes: bytes,
        mime_type: str,
        supplied_category: str,
        gender: str = "",
        category_description: str = "",
        product_name: str = "",
        product_description: str = "",
        brand_identity: dict[str, Any] | None = None,
        additional_instructions: str = "",
        default_identity: dict[str, Any] | None = None,
    ) -> dict[str, Any]:

        base64_image = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        image_data_url = (
            f"data:{mime_type};base64,{base64_image}"
        )

        identity = brand_identity or default_identity or {}
        system_prompt = """You are a professional fashion advertising art director.
Analyze the uploaded product image factually. Return ONLY valid JSON with exactly these fields:
category, detected_product, gender, primary_color, secondary_colors, pattern, material,
texture, style, product_shape, distinctive_details, visible_logo, recommended_display_method,
recommended_background, recommended_lighting, composition, image_editing_prompt.

Choose the best presentation for the actual product category and shape. Clothing may use an appropriate
mannequin; shoes need product photography on a pedestal/table; bags need a stand or elegant surface;
watches/jewelry need premium close-ups; perfumes need elegant staging; arbitrary new categories require
intelligent category-appropriate display. Never make a clothing mannequin choice for shoes or accessories
unless a garment is present.

The image_editing_prompt must be a concise, dynamic art direction for a locally composed advertisement
poster. Describe a suitable visual style and background for this actual product, while preserving the
uploaded product's identity, colors, patterns, material, texture, dimensions, and distinctive details.
Never suggest substituting the product or inventing features/accessories. Do not add prices, claims, or
watermarks.

Use the supplied category as the intended classification. Include a clearly factual result in category.
Do not hardcode or assume category-specific presentation until it is justified by the actual image.
All JSON string arrays must be arrays."""
        user_context = {
            "supplied_category": supplied_category,
            "supplied_gender": gender,
            "category_description": category_description,
            "product_name": product_name,
            "product_description": product_description,
            "brand_identity": identity,
            "additional_instructions": additional_instructions,
        }

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Analyze the actual image and produce the required JSON. Request context:\n"
                                    + json.dumps(user_context, ensure_ascii=False),
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_data_url
                            }
                        }
                    ]
                }
            ],
            temperature=0.2,
            max_completion_tokens=1200,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or ""
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            start = content.find("{")
            end = content.rfind("}")
            if start >= 0 and end > start:
                try:
                    return json.loads(content[start:end + 1])
                except json.JSONDecodeError:
                    pass
            raise RuntimeError("Groq returned invalid JSON for product analysis.")
