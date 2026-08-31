import datetime
import pytest

from app.prompts import (
    BraceletPromptTemplate,
    EarringPromptTemplate,
    NecklacePromptTemplate,
    PromptBuilder,
    PromptContext,
    PromptOptions,
    PromptResult,
    PromptValidationError,
    PromptValidator,
    RingPromptTemplate,
)
from app.schemas.product import ProductCategory


@pytest.fixture
def prompt_builder(tmp_path):
    return PromptBuilder(log_dir=tmp_path / "logs" / "prompts")


def test_prompt_template_selection(prompt_builder):
    """Test that PromptBuilder selects the correct template for each category."""
    categories = [
        (ProductCategory.NECKLACE, NecklacePromptTemplate),
        (ProductCategory.EARRING, EarringPromptTemplate),
        (ProductCategory.BRACELET, BraceletPromptTemplate),
        (ProductCategory.RING, RingPromptTemplate),
    ]

    for category, expected_template in categories:
        context = PromptContext(
            product_id="test_1",
            product_name="Test Product",
            category=category,
        )
        result = prompt_builder.build(context)
        assert isinstance(result, PromptResult)
        assert result.category == category
        assert result.version == "2.0.0"
        assert result.prompt != ""


def test_layered_prompt_composition(prompt_builder):
    """Test that generated prompts contain all 4 layered composition sections and universal negative constraints."""
    context = PromptContext(
        product_id="ring_1",
        product_name="Emerald Solitaire Ring",
        category=ProductCategory.RING,
        additional_details="Fit on ring finger of left hand",
    )
    options = PromptOptions(
        preserve_person=True,
        preserve_clothing=True,
        preserve_lighting=True,
        preserve_background=True,
        custom_directives=["Ensure diamond sparkle is preserved"],
    )

    result = prompt_builder.build(context, options)
    prompt_text = result.prompt

    # Layer 1: Preservation rules
    assert "PRESERVATION REQUIREMENTS:" in prompt_text
    assert "Emerald Solitaire Ring" in prompt_text
    assert "Ensure diamond sparkle is preserved" in prompt_text
    assert "Fit on ring finger of left hand" in prompt_text

    # Layer 2: Category specific instructions
    assert "CATEGORY INSTRUCTIONS (RING):" in prompt_text
    assert "finger" in prompt_text.lower()

    # Layer 3: Universal negative constraints
    assert "UNIVERSAL NEGATIVE CONSTRAINTS (DO NOT):" in prompt_text
    assert "• DO NOT redesign the jewellery." in prompt_text
    assert "• DO NOT replace or modify gemstones." in prompt_text

    # Layer 4: Output quality & photorealism instructions
    assert "OUTPUT QUALITY & PHOTOREALISM:" in prompt_text
    assert "commercial-quality jewellery advertisement photo" in prompt_text.lower()

    # Concise prompt check (~100 to 350 words)
    assert 100 <= result.word_count <= 350


def test_prompt_validation_failures():
    """Test that invalid contexts trigger PromptValidationError."""
    # Empty product ID
    with pytest.raises(PromptValidationError) as exc_info:
        PromptValidator.validate(
            PromptContext(product_id="", product_name="Valid Name", category=ProductCategory.RING),
            PromptOptions(),
        )
    assert "product_id" in str(exc_info.value).lower()

    # Empty product name
    with pytest.raises(PromptValidationError) as exc_info:
        PromptValidator.validate(
            PromptContext(product_id="ring1", product_name="   ", category=ProductCategory.RING),
            PromptOptions(),
        )
    assert "product_name" in str(exc_info.value).lower()


def test_prompt_logging_in_dev_mode(prompt_builder):
    """Test that generated prompts are saved to logs/prompts/YYYY-MM-DD_XXX.txt in dev mode."""
    context = PromptContext(
        product_id="bridal_necklace",
        product_name="Royal Bridal Necklace",
        category=ProductCategory.NECKLACE,
    )

    result = prompt_builder.build(context)
    assert result is not None

    # Verify log file creation
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    log_files = list(prompt_builder.log_dir.glob(f"{today_str}_*.txt"))
    assert len(log_files) > 0

    log_content = log_files[0].read_text(encoding="utf-8")
    assert "Royal Bridal Necklace" in log_content
    assert "=== GENERATED PROMPT LOG ===" in log_content


def test_options_customization(prompt_builder):
    """Test turning off optional preservation flags in composition."""
    context = PromptContext(
        product_id="bracelet_1",
        product_name="Gold Bangle",
        category=ProductCategory.BRACELET,
    )
    options = PromptOptions(
        preserve_background=False,
        preserve_clothing=False,
    )

    result = prompt_builder.build(context, options)
    assert "Retain the background environment" not in result.prompt
    assert "Retain the person's clothing" not in result.prompt
    assert "Retain the person's facial identity" in result.prompt
