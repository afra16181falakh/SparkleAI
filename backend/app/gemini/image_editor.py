import time
from typing import Optional
from google import genai
from google.genai.errors import APIError

from app.core.logging import get_logger
from app.core.settings import get_settings
from app.gemini.base import BaseImageEditor
from app.gemini.client import get_gemini_client
from app.gemini.exceptions import (
    GeminiAPIError,
    GeminiException,
    GeminiResponseError,
    GeminiSafetyBlockError,
)
from app.gemini.models import TryOnResult
from app.gemini.request_builder import GeminiRequestBuilder
from app.gemini.response_parser import GeminiResponseParser

logger = get_logger(__name__)


class GeminiImageEditor(BaseImageEditor):
    """
    Concrete implementation of BaseImageEditor for Gemini Image Editing (e.g. gemini-2.5-flash-image).
    """

    def __init__(self, client: Optional[genai.Client] = None):
        """
        Initialize GeminiImageEditor.

        :param client: Optional pre-configured genai.Client instance
        """
        self._client = client
        self._settings = get_settings()

    @property
    def client(self) -> genai.Client:
        if self._client is None:
            self._client = get_gemini_client()
        return self._client

    def edit_image(
        self,
        customer_image_bytes: bytes,
        reference_jewelry_bytes: bytes,
        prompt: str,
        customer_mime: str = "image/jpeg",
        jewelry_mime: str = "image/jpeg",
        model_override: Optional[str] = None,
    ) -> TryOnResult:
        """
        Send image editing request to Gemini model and parse result into TryOnResult.

        :param customer_image_bytes: Raw byte data of customer base photo
        :param reference_jewelry_bytes: Raw byte data of reference jewelry image
        :param prompt: Text instruction prompt for try-on editing
        :param customer_mime: MIME type of customer photo
        :param jewelry_mime: MIME type of reference jewelry image
        :param model_override: Optional model name override
        :return: TryOnResult
        """
        model_name = model_override or self._settings.GEMINI_MODEL
        max_retries = self._settings.GEMINI_MAX_RETRIES

        logger.info(f"Initiating Gemini image edit request using model [{model_name}]...")

        contents = GeminiRequestBuilder.build_tryon_request(
            customer_image_bytes=customer_image_bytes,
            reference_jewelry_bytes=reference_jewelry_bytes,
            prompt=prompt,
            customer_mime=customer_mime,
            jewelry_mime=jewelry_mime,
        )

        config = GeminiRequestBuilder.build_config()

        attempt = 0
        last_exception: Optional[Exception] = None

        while attempt < max_retries:
            attempt += 1
            try:
                logger.debug(f"Calling Gemini generate_content (Attempt {attempt}/{max_retries})...")
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )

                result = GeminiResponseParser.parse_tryon_response(response, model_name=model_name)
                logger.info(f"Gemini image editing succeeded on attempt {attempt}.")
                return result

            except (GeminiSafetyBlockError, GeminiResponseError) as e:
                # Do not retry on safety blocks or clear response structure errors
                logger.error(f"Gemini image editing failed with non-retriable error: {e.message}")
                raise e

            except APIError as e:
                last_exception = e
                logger.warning(
                    f"Gemini API Error on attempt {attempt}/{max_retries}: {e.message} (code: {getattr(e, 'code', 'N/A')})"
                )
                if attempt < max_retries:
                    sleep_time = 2 ** attempt
                    time.sleep(sleep_time)

            except Exception as e:
                last_exception = e
                logger.error(f"Unexpected error during Gemini image editing attempt {attempt}: {str(e)}")
                if attempt < max_retries:
                    time.sleep(2 ** attempt)

        raise GeminiAPIError(
            f"Failed to edit image after {max_retries} attempts. Last error: {str(last_exception)}",
            details={"model": model_name, "attempts": max_retries},
        ) from last_exception
