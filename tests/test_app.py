
import unittest
from io import BytesIO
from unittest.mock import patch

from pypdf import PdfWriter

from analysis import (
    parse_json_response,
    analyze_paper,
    generate_questions,
    chat_with_paper,
)
from pdf_processor import extract_pdf


class TestResearchAnalyst(unittest.TestCase):

    # Test 1: JSON response parsing
    def test_parse_json_response(self):
        response = '{"title": "AI Research"}'

        result = parse_json_response(response)

        self.assertEqual(result["title"], "AI Research")

    # Test 2: Research paper analysis
    @patch("analysis.call_gemini")
    def test_analyze_paper(self, mock_gemini):
        mock_gemini.return_value = '{"title": "Test Paper"}'

        result = analyze_paper(
            "Sample research paper text",
            "Beginner"
        )

        self.assertEqual(result["title"], "Test Paper")
        mock_gemini.assert_called_once()

    # Test 3: Viva question generation
    @patch("analysis.call_gemini")
    def test_generate_questions(self, mock_gemini):
        mock_gemini.return_value = (
            '{"questions": [{"question": "What is AI?", '
            '"answer": "Artificial Intelligence", '
            '"evidence": "AI definition"}]}'
        )

        result = generate_questions(
            "Sample paper text",
            "Beginner"
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["question"], "What is AI?")

    # Test 4: Chat with research paper
    @patch("analysis.call_gemini")
    def test_chat_with_paper(self, mock_gemini):
        mock_gemini.return_value = "AI is discussed in the paper."

        result = chat_with_paper(
            "Sample paper text",
            "What is AI?"
        )

        self.assertEqual(
            result,
            "AI is discussed in the paper."
        )

    # Test 5: Unreadable PDF handling
    def test_extract_pdf(self):
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)

        pdf_bytes = BytesIO()
        writer.write(pdf_bytes)

        with self.assertRaises(ValueError):
            extract_pdf(pdf_bytes.getvalue())


if __name__ == "__main__":
    unittest.main()
