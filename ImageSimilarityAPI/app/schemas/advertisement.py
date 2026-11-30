from typing import Any, Optional
from pydantic import BaseModel, Field


class AdvertisementDetectedAttributes(BaseModel):
    category: str = ""
    detected_product: str = ""
    gender: str = ""
    primary_color: str = ""
    secondary_colors: list[str] = Field(default_factory=list)
    pattern: str = ""
    material: str = ""
    texture: str = ""
    style: str = ""
    product_shape: str = ""
    distinctive_details: list[str] = Field(default_factory=list)
    visible_logo: str = ""
    recommended_display_method: str = ""
    recommended_background: str = ""
    recommended_lighting: str = ""
    composition: str = ""


class AdvertisementSteps(BaseModel):
    groq_analysis: bool
    image_editing: bool
    upscaling: bool


class AdvertisementData(BaseModel):
    advertisement_image: str
    category: str
    detected_attributes: dict[str, Any]
    generated_prompt: str
    steps: AdvertisementSteps
    processing_time_ms: int
    warnings: list[str] = Field(default_factory=list)


class AdvertisementResponse(BaseModel):
    success: bool
    message: str
    data: AdvertisementData
