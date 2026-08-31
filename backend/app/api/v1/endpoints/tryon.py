import io
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.api.dependencies import get_tryon_service_dep
from app.core.settings import get_settings
from app.gemini.exceptions import (
    GeminiAPIError,
    GeminiResponseError,
    GeminiSafetyBlockError,
)
from app.prompts.exceptions import PromptValidationError
from app.services.tryon_service import (
    InvalidImageError,
    ProductNotFoundError,
    TryOnService,
    TryOnServiceError,
)

router = APIRouter(prefix="/tryon", tags=["Try-On"])


@router.post(
    "",
    summary="Perform Virtual Jewellery Try-On",
    description="Perform virtual try-on in Repository mode (via model_id & product_id) or Live Gemini AI mode (via customer_image & product_id).",
    responses={
        200: {"content": {"image/png": {}, "image/jpeg": {}}, "description": "Try-on result image stream"},
        400: {"description": "Invalid input parameters or safety block"},
        404: {"description": "Product or (model_id, product_id) combination not found"},
        502: {"description": "AI model service error"},
    },
)
async def perform_tryon_endpoint(
    product_id: str = Form(..., description="Selected product ID (e.g. necklace1, bracelet1, ring1)"),
    customer_image: Optional[UploadFile] = File(None, description="Customer base image file (required in Live mode)"),
    model_id: Optional[str] = Form(None, description="Model ID (required in Repository mode e.g. face1, hand1)"),
    tryon_service: TryOnService = Depends(get_tryon_service_dep),
) -> StreamingResponse:
    """
    HTTP POST endpoint receiving multipart/form-data.
    Repository mode: requires model_id and product_id (customer_image optional/ignored).
    Live mode: requires customer_image upload and product_id.
    """
    settings = get_settings()
    mode = settings.TRYON_MODE.lower().strip()

    customer_image_bytes: Optional[bytes] = None
    content_type = "image/jpeg"

    if mode == "live":
        if not customer_image or not customer_image.filename:
            raise HTTPException(status_code=400, detail="customer_image file upload is required in Live mode.")
        try:
            customer_image_bytes = await customer_image.read()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to read uploaded image file: {str(e)}")
        content_type = customer_image.content_type or "image/jpeg"
    elif customer_image and customer_image.filename:
        try:
            customer_image_bytes = await customer_image.read()
            content_type = customer_image.content_type or "image/jpeg"
        except Exception:
            pass

    try:
        image_bytes, result_mime = tryon_service.perform_tryon(
            product_id=product_id,
            customer_image_bytes=customer_image_bytes,
            model_id=model_id,
            customer_mime=content_type,
        )

        ext = ".mp4" if (result_mime and result_mime.startswith("video/")) else ".png"
        filename = f"tryon_{model_id or 'result'}_{product_id}{ext}"
        return StreamingResponse(
            io.BytesIO(image_bytes),
            media_type=result_mime,
            headers={
                "Content-Disposition": f'inline; filename="{filename}"'
            },
        )

    except ProductNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except (InvalidImageError, PromptValidationError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except GeminiSafetyBlockError as e:
        raise HTTPException(status_code=400, detail=f"Image generation blocked by AI safety policy: {e.message}")
    except (GeminiAPIError, GeminiResponseError) as e:
        raise HTTPException(status_code=502, detail=f"AI model service error: {str(e)}")
    except TryOnServiceError as e:
        status = 400 if "model_id" in str(e) else 500
        raise HTTPException(status_code=status, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected server error during try-on: {str(e)}")
