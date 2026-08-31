from app.prompts.base import BasePromptTemplate
from app.prompts.models import PromptContext, PromptOptions


class BraceletPromptTemplate(BasePromptTemplate):
    """Prompt template specialized for bracelet virtual try-on."""

    def build_category_instructions(self, context: PromptContext, options: PromptOptions) -> str:
        return "\n".join([
            "CATEGORY INSTRUCTIONS (BRACELET):",
            f"• Place the supplied bracelet '{context.product_name}' naturally on the person's wrist.",
            "• Ensure it appears realistically worn and follows the person's arm pose.",
            "• Match existing lighting, reflections, perspective, and shadows.",
            "• Preserve the jewellery exactly as provided.",
        ])
