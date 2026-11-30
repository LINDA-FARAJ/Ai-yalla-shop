import io
from PIL import Image, UnidentifiedImageError


SUPPORTED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
SUPPORTED_MIME_TYPES = {
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/webp": "WEBP",
}


def validate_image(image_bytes: bytes, max_size: int) -> tuple[str, str]:
    if not image_bytes:
        raise ValueError("The image file is empty.")
    if len(image_bytes) > max_size:
        raise ValueError(
            f"The image exceeds the configured maximum size of {max_size} bytes."
        )

    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            image.verify()
            image_format = (image.format or "").upper()
    except (UnidentifiedImageError, OSError) as error:
        raise ValueError("The file is not a valid supported image.") from error

    if image_format not in SUPPORTED_IMAGE_FORMATS:
        raise ValueError(
            f"Unsupported image format: {image_format or 'unknown'}."
        )

    mime_type = {
        "JPEG": "image/jpeg",
        "PNG": "image/png",
        "WEBP": "image/webp",
    }[image_format]
    return mime_type, image_format.lower()
