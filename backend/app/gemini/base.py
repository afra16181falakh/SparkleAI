from abc import ABC, abstractmethod
from typing import Optional

from app.gemini.models import TryOnResult


class BaseImageEditor(ABC):
    """Abstract interface for AI Image Editors."""

    @abstractmethod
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
        Edit customer image with reference jewelry according to prompt.

        :param customer_image_bytes: Raw byte data of customer photo
        :param reference_jewelry_bytes: Raw byte data of reference jewelry image
        :param prompt: Text instructions for editing / overlay
        :param customer_mime: MIME type of customer image
        :param jewelry_mime: MIME type of reference jewelry image
        :param model_override: Optional override for model name
        :return: TryOnResult object
        """
        pass
