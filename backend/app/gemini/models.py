from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class TryOnResult(BaseModel):
    """Clean data transfer object containing try-on output image and metadata."""

    image_bytes: bytes = Field(..., description="Raw bytes of the edited/generated output image")
    mime_type: str = Field("image/png", description="MIME type of the output image")
    finish_reason: str = Field("STOP", description="Gemini finish reason (e.g. STOP, MAX_TOKENS, SAFETY)")
    raw_text: Optional[str] = Field(None, description="Optional explanatory text returned by Gemini")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Execution metadata (model, latency, parts count)")

    model_config = {
        "arbitrary_types_allowed": True
    }
