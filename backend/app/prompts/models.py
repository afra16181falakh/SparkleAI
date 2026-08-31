from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.product import ProductCategory


class PromptContext(BaseModel):
    """Simplified context describing the product and try-on intent."""
    model_config = ConfigDict(extra="allow")

    product_id: str = Field(..., description="Unique product ID")
    product_name: str = Field(..., description="Human readable product name")
    category: ProductCategory = Field(..., description="Product category enum")
    additional_details: Optional[str] = Field(None, description="Optional extra description or style notes")


class PromptOptions(BaseModel):
    """Options to control prompt generation features."""
    model_config = ConfigDict(extra="allow")

    preserve_person: bool = True
    preserve_clothing: bool = True
    preserve_background: bool = True
    preserve_lighting: bool = True
    custom_directives: Optional[List[str]] = None


class PromptResult(BaseModel):
    """Result payload produced by the prompt engine."""
    model_config = ConfigDict(extra="allow")

    prompt: str = Field(..., description="Final text prompt for Gemini image editing")
    category: ProductCategory = Field(..., description="Target product category")
    version: str = Field("1.0.0", description="Prompt engine version")
    context: PromptContext
    options: PromptOptions
    word_count: int = Field(..., description="Word count of generated prompt")
    metadata: Dict[str, Any] = Field(default_factory=dict)
