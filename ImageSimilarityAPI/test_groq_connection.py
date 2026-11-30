from pathlib import Path

from app.services.groq_service import GroqService


def main():
    print("Connecting to Groq Vision...")

    try:
        image_path = Path("test_image.jpg")

        if not image_path.exists():
            raise FileNotFoundError(
                "Please add test_image.jpg to the project root."
            )

        image_bytes = image_path.read_bytes()

        groq_service = GroqService()

        result = groq_service.analyze_image_bytes(
            image_bytes=image_bytes,
            mime_type="image/jpeg",
            supplied_category="Unknown",
        )

        print("\nGroq connection successful!")
        print("\nImage analysis result:")
        print(result)

    except Exception as error:
        print("\nGroq connection failed!")
        print(f"Error: {error}")


if __name__ == "__main__":
    main()