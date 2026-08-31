class PromptEngineError(Exception):
    """Base exception for all prompt engine errors."""
    pass


class PromptValidationError(PromptEngineError):
    """Raised when prompt context or options fail validation."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}
