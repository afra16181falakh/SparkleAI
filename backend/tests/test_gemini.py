import unittest
from unittest.mock import MagicMock
from google.genai import types

from app.gemini import (
    GeminiRequestBuilder,
    GeminiResponseParser,
    GeminiSafetyBlockError,
    GeminiResponseError,
    TryOnResult,
)


class TestGeminiIntegration(unittest.TestCase):
    def test_request_builder(self):
        cust_bytes = b"customer_image_data"
        jewel_bytes = b"jewelry_image_data"
        prompt = "Add silver ring to finger"

        parts = GeminiRequestBuilder.build_tryon_request(
            customer_image_bytes=cust_bytes,
            reference_jewelry_bytes=jewel_bytes,
            prompt=prompt,
            customer_mime="image/png",
            jewelry_mime="image/png",
        )

        self.assertEqual(len(parts), 3)
        self.assertIsInstance(parts[0], types.Part)
        self.assertIsInstance(parts[1], types.Part)
        self.assertIn("Instruction: Add silver ring to finger", parts[2])

    def test_response_parser_success(self):
        mock_response = MagicMock()
        mock_candidate = MagicMock()
        mock_candidate.finish_reason = "STOP"

        mock_part = MagicMock()
        mock_inline_data = MagicMock()
        mock_inline_data.data = b"output_image_bytes"
        mock_inline_data.mime_type = "image/png"
        mock_part.inline_data = mock_inline_data

        mock_content = MagicMock()
        mock_content.parts = [mock_part]
        mock_candidate.content = mock_content
        mock_response.candidates = [mock_candidate]

        result = GeminiResponseParser.parse_tryon_response(mock_response, model_name="gemini-2.5-flash-image")

        self.assertIsInstance(result, TryOnResult)
        self.assertEqual(result.image_bytes, b"output_image_bytes")
        self.assertEqual(result.mime_type, "image/png")
        self.assertEqual(result.finish_reason, "STOP")

    def test_response_parser_safety_block(self):
        mock_response = MagicMock()
        mock_candidate = MagicMock()
        mock_candidate.finish_reason = "SAFETY"
        mock_response.candidates = [mock_candidate]

        with self.assertRaises(GeminiSafetyBlockError):
            GeminiResponseParser.parse_tryon_response(mock_response, model_name="gemini-2.5-flash-image")

    def test_response_parser_missing_image(self):
        mock_response = MagicMock()
        mock_candidate = MagicMock()
        mock_candidate.finish_reason = "STOP"

        mock_part = MagicMock()
        mock_part.inline_data = None
        mock_part.text = "I cannot fulfill this request."

        mock_content = MagicMock()
        mock_content.parts = [mock_part]
        mock_candidate.content = mock_content
        mock_response.candidates = [mock_candidate]

        with self.assertRaises(GeminiResponseError):
            GeminiResponseParser.parse_tryon_response(mock_response, model_name="gemini-2.5-flash-image")


if __name__ == "__main__":
    unittest.main()
