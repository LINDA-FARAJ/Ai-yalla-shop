
import mimetypes
from pathlib import Path

from app.services.image_comparison import ImageComparisonService


def load_image(image_path: str):
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Image not found: {path}"
        )

    mime_type, _ = mimetypes.guess_type(str(path))

    if not mime_type or not mime_type.startswith("image/"):
        raise ValueError(
            f"Unsupported image format: {path}"
        )

    return path.read_bytes(), mime_type


def main():
    print("Starting image comparison...")

    try:
        reference_bytes, reference_mime = load_image(
            "test_image.jpg"
        )

        candidate_bytes, candidate_mime = load_image(
            "candidate_image.jpg"
        )

        comparison_service = ImageComparisonService()

        result = comparison_service.compare_images(
            reference_bytes=reference_bytes,
            reference_mime=reference_mime,
            candidate_bytes=candidate_bytes,
            candidate_mime=candidate_mime,
        )

        print("\nComparison successful!")
        print("\nSimilarity Score:")
        print(f"{result['similarity_score']}%")

        print("\nMatching Features:")
        for feature in result["matching_features"]:
            print(f"- {feature}")

        print("\nDifferences:")
        for difference in result["differences"]:
            print(f"- {difference}")

        print("\nExplanation:")
        print(result["explanation"])

    except Exception as error:
        print("\nComparison failed!")
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
