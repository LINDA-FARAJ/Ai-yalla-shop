
from pydantic import BaseModel, Field


class ImageMatch(BaseModel):
    filename: str
    similarity_score: float = Field(ge=0, le=100)
    matching_features: list[str]
    differences: list[str]
    explanation: str


class ImageSearchResponse(BaseModel):
    total_candidates: int
    successful_comparisons: int
    results: list[ImageMatch]
    errors: list[str]
