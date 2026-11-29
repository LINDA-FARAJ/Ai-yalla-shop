
import json

from app.services.groq_service import GroqService
from app.core.config import settings

class ImageComparisonService:

    def __init__(self):
        self.groq = GroqService()

    def compare_images(
        self,
        reference_bytes: bytes,
        reference_mime: str,
        candidate_bytes: bytes,
        candidate_mime: str,
    ) -> dict:

        import base64

        reference_base64 = base64.b64encode(
            reference_bytes
        ).decode("utf-8")

        candidate_base64 = base64.b64encode(
            candidate_bytes
        ).decode("utf-8")

        prompt = """
You are an expert fashion product image comparison assistant.

Compare the REFERENCE IMAGE with the CANDIDATE IMAGE.

Evaluate their visual similarity based on:

1. Garment category and type: 25%
2. Design and silhouette: 25%
3. Color and patterns: 20%
4. Clothing details: 20%
5. Material and texture appearance: 10%

Important instructions:
- Focus on the clothing, not the person or background.
- Do not consider two items similar just because they have the same color.
- Compare the actual garment design and visible details.
- Return a score between 0 and 100.
- Be objective and do not exaggerate similarity.

Return ONLY a valid JSON object with this structure:

{
    "similarity_score": 0,
    "matching_features": [],
    "differences": [],
    "explanation": ""
}
"""

        response = self.groq.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "text",
                            "text": "REFERENCE IMAGE:"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": (
                                    f"data:{reference_mime};base64,"
                                    f"{reference_base64}"
                                )
                            }
                        },
                        {
                            "type": "text",
                            "text": "CANDIDATE IMAGE:"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": (
                                    f"data:{candidate_mime};base64,"
                                    f"{candidate_base64}"
                                )
                            }
                        }
                    ]
                }
            ],
            temperature=0.1,
            max_completion_tokens=512,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content

        result = json.loads(content)

        score = float(result["similarity_score"])

        result["similarity_score"] = max(
            0,
            min(100, score)
        )

        return result
