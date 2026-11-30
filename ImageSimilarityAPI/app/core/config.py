import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
    MAX_IMAGE_SIZE: int = int(os.getenv("MAX_IMAGE_SIZE", "4194304"))
    DEFAULT_IMAGE_RATIO: str = os.getenv("DEFAULT_IMAGE_RATIO", "4:5")
    CACHE_EXPIRATION_SECONDS: int = int(
        os.getenv("CACHE_EXPIRATION_SECONDS", "86400")
    )
    CACHE_DIR: str = os.getenv("ADVERTISEMENT_CACHE_DIR", ".cache/advertisements")
    OUTPUT_DIR: str = os.getenv("ADVERTISEMENT_OUTPUT_DIR", "generated")
    DEFAULT_BRAND_IDENTITY: dict = {
        "primary_color": os.getenv("DEFAULT_PRIMARY_COLOR", "#111111"),
        "secondary_color": os.getenv("DEFAULT_SECONDARY_COLOR", "#FFFFFF"),
        "accent_color": os.getenv("DEFAULT_ACCENT_COLOR", ""),
        "background_colors": [],
        "logo_url": "",
        "preferred_visual_style": "clean premium commercial fashion photography",
        "aspect_ratio": os.getenv("DEFAULT_IMAGE_RATIO", "4:5"),
        "other_brand_instructions": "",
    }


settings = Settings()