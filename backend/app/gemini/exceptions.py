"""
Gemini-specific exception hierarchy.
"""


class GeminiException(Exception):
    """Base exception for all Gemini AI operations."""

    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class GeminiAPIError(GeminiException):
    """Raised when the Gemini API returns an error or network request fails."""

    pass


class GeminiSafetyBlockError(GeminiException):
    """Raised when content generation is blocked by Gemini safety filters."""

    pass


class GeminiResponseError(GeminiException):
    """Raised when the response is malformed or contains no image output."""

    pass


class GeminiConfigurationError(GeminiException):
    """Raised when Gemini configuration (e.g., missing API key) is invalid."""

    pass
