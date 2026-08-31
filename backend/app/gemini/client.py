import os
from typing import Optional
from google import genai

from app.core.settings import get_settings
from app.gemini.exceptions import GeminiConfigurationError


def get_gemini_client(api_key: Optional[str] = None) -> genai.Client:
    """
    Initialize and return Google GenAI Client.

    :param api_key: Optional explicit API key override
    :return: genai.Client instance
    :raises GeminiConfigurationError: If no API key is available
    """
    settings = get_settings()
    key = api_key or settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")

    if not key:
        raise GeminiConfigurationError(
            "Gemini API key is not configured. Please set GEMINI_API_KEY in .env file or environment variables."
        )

    try:
        client = genai.Client(api_key=key)
        return client
    except Exception as e:
        raise GeminiConfigurationError(f"Failed to initialize Gemini SDK client: {str(e)}") from e
