import datetime
from pathlib import Path
from typing import Dict, Optional

from app.core.logging import get_logger
from app.core.settings import get_settings
from app.prompts.base import BasePromptTemplate
from app.prompts.bracelets import BraceletPromptTemplate
from app.prompts.earrings import EarringPromptTemplate
from app.prompts.exceptions import PromptValidationError
from app.prompts.models import PromptContext, PromptOptions, PromptResult
from app.prompts.necklaces import NecklacePromptTemplate
from app.prompts.rings import RingPromptTemplate
from app.prompts.validator import PromptValidator
from app.schemas.product import ProductCategory

logger = get_logger(__name__)


class PromptBuilder:
    """
    Factory & builder for category-specific AI prompts.
    Selects correct template, validates input context, generates prompt string,
    calculates word count, and logs generated prompts to disk in development mode.
    """

    VERSION = "2.0.0"

    def __init__(self, log_dir: Optional[Path] = None):
        settings = get_settings()
        self.log_dir = Path(log_dir or (Path(__file__).parent.parent.parent / "logs" / "prompts"))
        self._templates: Dict[ProductCategory, BasePromptTemplate] = {
            ProductCategory.NECKLACE: NecklacePromptTemplate(),
            ProductCategory.EARRING: EarringPromptTemplate(),
            ProductCategory.BRACELET: BraceletPromptTemplate(),
            ProductCategory.RING: RingPromptTemplate(),
        }

    def build(self, context: PromptContext, options: Optional[PromptOptions] = None) -> PromptResult:
        """
        Builds a production-ready prompt for Gemini image editing.

        :param context: PromptContext containing product details & try-on parameters
        :param options: Optional PromptOptions controlling rendering directives
        :return: PromptResult
        """
        options = options or PromptOptions()
        
        # Validate inputs
        PromptValidator.validate(context, options)

        # Normalize category
        category = ProductCategory.normalize(context.category)

        # Select template
        template = self._templates.get(category)
        if not template:
            raise PromptValidationError(f"No prompt template registered for category '{category}'")

        # Generate prompt text
        prompt_text = template.generate(context, options)
        word_count = len(prompt_text.split())

        # Log prompt to file in dev mode
        self._log_prompt_if_dev(context, options, prompt_text)

        logger.info(f"Built prompt for product '{context.product_name}' ({category.value}) - {word_count} words.")

        return PromptResult(
            prompt=prompt_text,
            category=category,
            version=template.ENGINE_VERSION,
            context=context,
            options=options,
            word_count=word_count,
        )

    def _log_prompt_if_dev(self, context: PromptContext, options: PromptOptions, prompt_text: str) -> Optional[Path]:
        """Logs prompt text to logs/prompts/YYYY-MM-DD_XXX.txt in development mode."""
        settings = get_settings()
        # Log if debug mode or development environment
        if not (settings.DEBUG or settings.APP_ENV.lower() == "development"):
            return None

        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            today_str = datetime.date.today().strftime("%Y-%m-%d")

            # Determine next sequence number YYYY-MM-DD_XXX.txt
            existing_files = list(self.log_dir.glob(f"{today_str}_*.txt"))
            next_seq = 1
            if existing_files:
                seqs = []
                for f in existing_files:
                    try:
                        seq_part = f.stem.split("_")[-1]
                        seqs.append(int(seq_part))
                    except ValueError:
                        pass
                if seqs:
                    next_seq = max(seqs) + 1

            filename = f"{today_str}_{next_seq:03d}.txt"
            filepath = self.log_dir / filename

            header = (
                f"=== GENERATED PROMPT LOG ===\n"
                f"Timestamp   : {datetime.datetime.now().isoformat()}\n"
                f"Product ID  : {context.product_id}\n"
                f"Product Name: {context.product_name}\n"
                f"Category    : {context.category.value}\n"
                f"Version     : {self.VERSION}\n"
                f"===========================\n\n"
            )

            filepath.write_text(header + prompt_text, encoding="utf-8")
            logger.debug(f"Saved generated prompt log to {filepath}")
            return filepath
        except Exception as e:
            logger.warning(f"Failed to log prompt file in development mode: {e}")
            return None


# Global builder instance
_prompt_builder_instance: Optional[PromptBuilder] = None


def get_prompt_builder() -> PromptBuilder:
    """Accessor/singleton for PromptBuilder."""
    global _prompt_builder_instance
    if _prompt_builder_instance is None:
        _prompt_builder_instance = PromptBuilder()
    return _prompt_builder_instance
