from app.prompts.base import BasePromptTemplate
from app.prompts.models import PromptContext, PromptOptions


class RingPromptTemplate(BasePromptTemplate):
    """Prompt template specialized for ring virtual try-on."""

    def build_category_instructions(self, context: PromptContext, options: PromptOptions) -> str:
        return "\n".join([
            "CATEGORY INSTRUCTIONS (RING):",
            f"• Place the supplied ring '{context.product_name}' naturally on the person's finger.",
            "• Ensure it appears realistically worn and follows the person's hand pose.",
            "• Match existing lighting, reflections, perspective, and shadows.",
            "• Preserve the jewellery exactly as provided.",
        ])
