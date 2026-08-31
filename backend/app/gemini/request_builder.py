"""
Builder utility for Gemini SDK requests.
"""
from typing import List, Union
from google.genai import types


class GeminiRequestBuilder:
    """Utility class to assemble request payloads for the Google GenAI SDK."""

    @staticmethod
    def build_tryon_request(
        customer_image_bytes: bytes,
        reference_jewelry_bytes: bytes,
        prompt: str,
        customer_mime: str = "image/jpeg",
        jewelry_mime: str = "image/jpeg",
    ) -> List[Union[types.Part, str]]:
        """
        Assemble multimodal contents list containing customer image, reference jewelry, and instruction prompt.

        :param customer_image_bytes: Raw bytes of customer photo
        :param reference_jewelry_bytes: Raw bytes of reference jewelry item
        :param prompt: Editing instruction prompt
        :param customer_mime: MIME type of customer image
        :param jewelry_mime: MIME type of reference jewelry image
        :return: List of Google GenAI SDK Part objects and prompt strings
        """
        customer_part = types.Part.from_bytes(
            data=customer_image_bytes,
            mime_type=customer_mime,
        )

        jewelry_part = types.Part.from_bytes(
            data=reference_jewelry_bytes,
            mime_type=jewelry_mime,
        )

        formatted_prompt = (
            f"Image 1: Customer Base Photo.\n"
            f"Image 2: Reference Jewelry Item.\n\n"
            f"Instruction: {prompt.strip()}"
        )

        return [customer_part, jewelry_part, formatted_prompt]

    @staticmethod
    def build_config(
        temperature: float = 0.4,
    ) -> types.GenerateContentConfig:
        """
        Assemble GenerateContentConfig settings for Gemini content generation.
        """
        return types.GenerateContentConfig(
            temperature=temperature,
        )
