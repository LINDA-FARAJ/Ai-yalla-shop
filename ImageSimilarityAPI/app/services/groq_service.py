
import base64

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
        mime_type: str
    ) -> str:

        base64_image = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        image_data_url = (
            f"data:{mime_type};base64,{base64_image}"
        )

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Describe this image clearly. "
                                "Mention the main objects, colors, "
                                "visual details, and background."
                            )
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
            max_completion_tokens=512,
        )

        return response.choices[0].message.content
