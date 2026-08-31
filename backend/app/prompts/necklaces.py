from app.prompts.base import BasePromptTemplate
from app.prompts.models import PromptContext, PromptOptions


class NecklacePromptTemplate(BasePromptTemplate):
    """Prompt template specialized for necklace virtual try-on."""

    def build_category_instructions(self, context: PromptContext, options: PromptOptions) -> str:
        return "\n".join([
            "CATEGORY INSTRUCTIONS (NECKLACE):",
            f"• Place the supplied necklace '{context.product_name}' naturally on the person's neck.",
            "• Ensure it appears realistically worn and follows the person's pose and posture.",
            "• Match existing lighting, reflections, perspective, and shadows.",
            "• Preserve the jewellery exactly as provided.",
        ])
