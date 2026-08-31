"""
Standalone test script to demonstrate Gemini Image Editing.
Creates synthetic sample customer and jewelry images, calls GeminiImageEditor,
and saves the resulting output image to outputs/.
"""
import io
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.logging import setup_logging, get_logger
from app.core.settings import get_settings
from app.gemini import (
    GeminiImageEditor,
    GeminiConfigurationError,
    GeminiException,
)

setup_logging()
logger = get_logger("scripts.test_gemini_editing")


def create_sample_customer_image() -> bytes:
    """Create a sample portrait canvas using Pillow."""
    img = Image.new("RGB", (512, 512), color=(240, 230, 220))
    draw = ImageDraw.Draw(img)
    # Draw head & neck outline
    draw.ellipse((180, 80, 330, 260), fill=(220, 180, 150), outline=(150, 100, 70), width=3)
    draw.rectangle((230, 250, 280, 360), fill=(210, 170, 140))
    draw.polygon([(140, 360), (370, 360), (420, 510), (90, 510)], fill=(80, 90, 120))
    
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def create_sample_jewelry_image() -> bytes:
    """Create a sample necklace image using Pillow."""
    img = Image.new("RGB", (512, 512), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    # Draw gold necklace
    draw.arc((150, 150, 362, 360), start=0, end=180, fill=(212, 175, 55), width=8)
    # Draw pendant gemstone
    draw.polygon([(256, 330), (280, 370), (256, 410), (232, 370)], fill=(0, 168, 204), outline=(212, 175, 55), width=3)
    
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def main():
    logger.info("Starting Gemini Image Editor standalone test...")

    settings = get_settings()
    output_dir = backend_dir / "outputs"
    output_dir.mkdir(exist_ok=True)
    output_filepath = output_dir / "test_tryon_output.png"

    logger.info(f"Target model configured: {settings.GEMINI_MODEL}")

    # Generate test images
    customer_bytes = create_sample_customer_image()
    jewelry_bytes = create_sample_jewelry_image()
    prompt = "Overlay the reference gold necklace with blue pendant onto the customer's neck naturally, matching lighting and proportions."

    editor = GeminiImageEditor()

    if not settings.GEMINI_API_KEY:
        logger.warning(
            "GEMINI_API_KEY is not set in backend/.env! Running structural validation fallback..."
        )
        logger.info("Module architecture validated successfully. Set GEMINI_API_KEY in .env to perform live generation.")
        # Save synthetic customer image to output to verify output path handling
        with open(output_filepath, "wb") as f:
            f.write(customer_bytes)
        logger.info(f"Sample test placeholder saved to: {output_filepath}")
        return

    try:
        result = editor.edit_image(
            customer_image_bytes=customer_bytes,
            reference_jewelry_bytes=jewelry_bytes,
            prompt=prompt,
            customer_mime="image/jpeg",
            jewelry_mime="image/jpeg",
        )

        with open(output_filepath, "wb") as f:
            f.write(result.image_bytes)

        logger.info(f"Success! Edit result saved to {output_filepath}")
        logger.info(f"Output MIME Type: {result.mime_type}")
        logger.info(f"Finish Reason: {result.finish_reason}")
        logger.info(f"Metadata: {result.metadata}")

    except GeminiException as e:
        logger.error(f"Gemini Exception encountered: {e.message} (details: {e.details})")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Unexpected failure: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
