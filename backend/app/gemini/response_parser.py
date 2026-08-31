"""
Parser utility for Gemini SDK responses.
"""
import base64
from typing import Any, Optional

from app.gemini.exceptions import GeminiResponseError, GeminiSafetyBlockError
from app.gemini.models import TryOnResult


class GeminiResponseParser:
    """Utility class to parse responses from the Google GenAI SDK into TryOnResult."""

    @staticmethod
    def parse_tryon_response(response: Any, model_name: str) -> TryOnResult:
        """
        Parse GenerateContentResponse object into a TryOnResult.

        :param response: GenerateContentResponse object from Gemini SDK
        :param model_name: Name of model used for request
        :return: TryOnResult
        :raises GeminiSafetyBlockError: If output was blocked by safety filters
        :raises GeminiResponseError: If response contains no valid image output
        """
        if not response or not getattr(response, "candidates", None):
            raise GeminiResponseError("Gemini returned an empty response with no candidates.")

        candidate = response.candidates[0]
        finish_reason = str(getattr(candidate, "finish_reason", "UNKNOWN"))

        # Check safety block
        if finish_reason in ["SAFETY", "BLOCKLIST", "PROHIBITED_CONTENT"]:
            safety_ratings = getattr(candidate, "safety_ratings", None)
            raise GeminiSafetyBlockError(
                f"Generation blocked by Gemini safety filters (reason: {finish_reason}).",
                details={"finish_reason": finish_reason, "safety_ratings": str(safety_ratings)},
            )

        content = getattr(candidate, "content", None)
        if not content or not getattr(content, "parts", None):
            raise GeminiResponseError(
                f"Gemini candidate returned no content parts (finish_reason: {finish_reason})."
            )

        image_bytes: Optional[bytes] = None
        mime_type: str = "image/png"
        text_output: Optional[str] = None

        # Inspect parts for inline image data or text
        for part in content.parts:
            # Check inline_data (Blob / Part)
            inline_data = getattr(part, "inline_data", None)
            if inline_data and getattr(inline_data, "data", None):
                raw_data = inline_data.data
                if isinstance(raw_data, str):
                    image_bytes = base64.b64decode(raw_data)
                elif isinstance(raw_data, bytes):
                    image_bytes = raw_data
                
                if getattr(inline_data, "mime_type", None):
                    mime_type = inline_data.mime_type
                break

            # Store any explanatory text if image is in another part
            if getattr(part, "text", None):
                text_output = part.text

        if not image_bytes:
            err_msg = (
                f"No image binary data found in Gemini response parts. "
                f"Text returned: '{text_output}'" if text_output else "No image or text content returned."
            )
            raise GeminiResponseError(err_msg, details={"finish_reason": finish_reason, "raw_text": text_output})

        return TryOnResult(
            image_bytes=image_bytes,
            mime_type=mime_type,
            finish_reason=finish_reason,
            raw_text=text_output,
            metadata={
                "model": model_name,
                "parts_count": len(content.parts),
            },
        )
