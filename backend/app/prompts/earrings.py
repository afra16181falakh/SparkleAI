from app.prompts.base import BasePromptTemplate
from app.prompts.models import PromptContext, PromptOptions


class EarringPromptTemplate(BasePromptTemplate):
    """Prompt template specialized for earring virtual try-on."""

    def build_category_instructions(self, context: PromptContext, options: PromptOptions) -> str:
        return "\n".join([
            "CATEGORY INSTRUCTIONS (EARRINGS):",
            f"• Place the supplied earring(s) '{context.product_name}' naturally on the person's visible ear(s).",
            "• Ensure they appear realistically worn and follow the person's head pose.",
            "• Match existing lighting, hair occlusion, reflections, perspective, and shadows.",
            "• Preserve the jewellery exactly as provided.",
        ])
