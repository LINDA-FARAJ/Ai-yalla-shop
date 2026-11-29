
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool
import time

from app.schemas.image_schema import (
    ImageMatch,
    ImageSearchResponse,
)
from app.services.image_comparison import ImageComparisonService


router = APIRouter(
    prefix="/api/images",
    tags=["Image Similarity"]
)


ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}


@router.post("/search", response_model=ImageSearchResponse)
async def search_similar_images(
    reference_image: UploadFile = File(...),
    candidate_images: list[UploadFile] = File(...),
    top_k: int = Form(5),
):
    # Start measuring total request time
    request_start_time = time.time()

    # Validate reference image format
    if reference_image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported reference image format."
        )

    # Validate candidate images
    if not candidate_images:
        raise HTTPException(
            status_code=400,
            detail="At least one candidate image is required."
        )

    if len(candidate_images) > 20:
        raise HTTPException(
            status_code=400,
            detail="Maximum 20 candidate images per request."
        )

    if top_k < 1:
        raise HTTPException(
            status_code=400,
            detail="top_k must be at least 1."
        )

    for candidate in candidate_images:
        if candidate.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported image format: {candidate.filename}"
            )

    # Read reference image
    reference_bytes = await reference_image.read()

    if not reference_bytes:
        raise HTTPException(
            status_code=400,
            detail="Reference image is empty."
        )

    # Initialize comparison service
    comparison_service = ImageComparisonService()

    results = []
    errors = []

    # Compare each candidate image
    for candidate in candidate_images:
        start_time = time.time()

        print(
            f"Starting comparison: {candidate.filename}"
        )

        try:
            candidate_bytes = await candidate.read()

            if not candidate_bytes:
                errors.append(
                    f"{candidate.filename}: Empty image."
                )

                print(
                    f"Skipped empty image: {candidate.filename}"
                )

                continue

            comparison = await run_in_threadpool(
                comparison_service.compare_images,
                reference_bytes,
                reference_image.content_type,
                candidate_bytes,
                candidate.content_type,
            )

            # Calculate individual comparison duration
            elapsed_time = time.time() - start_time

            print(
                f"Finished comparison: {candidate.filename} "
                f"in {elapsed_time:.2f} seconds"
            )

            # Store successful result
            results.append(
                ImageMatch(
                    filename=candidate.filename or "unknown",
                    similarity_score=comparison["similarity_score"],
                    matching_features=comparison["matching_features"],
                    differences=comparison["differences"],
                    explanation=comparison["explanation"],
                )
            )

        except Exception as error:
            elapsed_time = time.time() - start_time

            print(
                f"Failed comparison: {candidate.filename} "
                f"after {elapsed_time:.2f} seconds"
            )

            print(
                f"Error details: {str(error)}"
            )

            errors.append(
                f"{candidate.filename}: {str(error)}"
            )

    # Sort results by similarity score (highest first)
    results.sort(
        key=lambda item: item.similarity_score,
        reverse=True
    )

    # Calculate total request duration
    total_elapsed_time = time.time() - request_start_time

    print("-" * 50)
    print(
        f"Total candidates: {len(candidate_images)}"
    )
    print(
        f"Successful comparisons: {len(results)}"
    )
    print(
        f"Failed comparisons: {len(errors)}"
    )
    print(
        f"Total request completed in "
        f"{total_elapsed_time:.2f} seconds"
    )
    print("-" * 50)

    # Return top matching images
    return ImageSearchResponse(
        total_candidates=len(candidate_images),
        successful_comparisons=len(results),
        results=results[:top_k],
        errors=errors,
    )
