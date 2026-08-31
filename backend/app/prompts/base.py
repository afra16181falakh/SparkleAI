from abc import ABC, abstractmethod
from app.prompts.models import PromptContext, PromptOptions


class BasePromptTemplate(ABC):
    """
    Abstract base class implementing Layered Prompt Composition for Gemini 3.1 Flash Image.

    Composition Layers:
    1. Common Preservation Rules
    2. Category Specific Instructions
    3. Universal Negative Constraints
    4. Output Quality & Photorealism Instructions
    """

    ENGINE_VERSION = "2.0.0"

    def build_preservation_rules(self, context: PromptContext, options: PromptOptions) -> str:
        lines = [
            f"TASK: Perform a high-end commercial virtual try-on edit placing the reference jewellery '{context.product_name}' onto the person in the photo.",
            "",
            "PRESERVATION REQUIREMENTS:",
            f"• Preserve the supplied jewellery '{context.product_name}' (ID: {context.product_id}) exactly as provided in the reference image.",
            "• Retain exact jewellery design, gemstones, metal color, surface texture, engraving, proportions, and fine details.",
        ]

        if options.preserve_person:
            lines.append("• Retain the person's facial identity, skin tone, facial features, hairstyle, body pose, and expression completely unchanged.")

        if options.preserve_clothing:
            lines.append("• Retain the person's clothing, fabrics, neckline, and attire intact.")

        if options.preserve_background:
            lines.append("• Retain the background environment, scene composition, and lighting setup unmodified.")

        if options.custom_directives:
            for directive in options.custom_directives:
                lines.append(f"• {directive}")

        if context.additional_details:
            lines.append(f"• {context.additional_details}")

        return "\n".join(lines)

    @abstractmethod
    def build_category_instructions(self, context: PromptContext, options: PromptOptions) -> str:
        """Category specific placement instructions focused on intended realistic result."""
        pass

    def build_negative_constraints(self, options: PromptOptions) -> str:
        return "\n".join([
            "UNIVERSAL NEGATIVE CONSTRAINTS (DO NOT):",
            "• DO NOT redesign the jewellery.",
            "• DO NOT change the jewellery shape or proportions.",
            "• DO NOT replace or modify gemstones.",
            "• DO NOT change the metal colour or texture.",
            "• DO NOT modify facial features, skin tone, or hairstyle.",
            "• DO NOT change clothing or body pose.",
            "• DO NOT alter the background or crop/recompose the image.",
        ])

    def build_output_quality_instructions(self) -> str:
        return "\n".join([
            "OUTPUT QUALITY & PHOTOREALISM:",
            "• Produce a commercial-quality jewellery advertisement photo.",
            "• Ensure seamless visual integration with natural depth, realistic contact shadows, specular reflections, and correct occlusion.",
        ])

    def generate(self, context: PromptContext, options: PromptOptions) -> str:
        """Composes all layers into the final Gemini editing prompt."""
        sections = [
            self.build_preservation_rules(context, options),
            self.build_category_instructions(context, options),
            self.build_negative_constraints(options),
            self.build_output_quality_instructions(),
        ]
        return "\n\n".join(section for section in sections if section.strip())
