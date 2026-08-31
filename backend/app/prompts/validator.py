from app.prompts.exceptions import PromptValidationError
from app.prompts.models import PromptContext, PromptOptions
from app.schemas.product import ProductCategory


class PromptValidator:
    """Validator for PromptContext and PromptOptions."""

    @staticmethod
    def validate(context: PromptContext, options: PromptOptions) -> None:
        if not context.product_id or not context.product_id.strip():
            raise PromptValidationError("product_id cannot be empty")

        if not context.product_name or not context.product_name.strip():
            raise PromptValidationError("product_name cannot be empty")

        if not isinstance(context.category, ProductCategory):
            try:
                ProductCategory.normalize(str(context.category))
            except ValueError as e:
                raise PromptValidationError(f"Invalid product category: {e}")
