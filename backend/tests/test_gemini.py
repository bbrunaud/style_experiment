import mimetypes
import unittest

from pathlib import Path
from google import genai

from config import GEMINI_MODEL, GEMINI_API_KEY
from schemas import ClothingAnalysis, GARMENT_ROLE
from services.clothing_analyzer import analyze_clothing_image


class TestGeminiClient(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = genai.Client(api_key=GEMINI_API_KEY)

    def test_hello_world(self):
        response = self.client.models.generate_content(
            model=GEMINI_MODEL,
            contents="Say hello in one short sentence."
        )

        self.assertIsNotNone(response.text)
        self.assertTrue(response.text.strip())

        print(f"\nModel: {GEMINI_MODEL}")
        print(f"Response: {response.text}")




class TestClothingAnalyzer(unittest.TestCase):

    def test_analyze_clothing_image(self):

        # Find test images
        test_data_dir = Path(__file__).resolve().parents[2] / "test_data"

        images = [
            file for file in test_data_dir.rglob("*")
            if file.is_file()
            and file.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
        ]

        self.assertTrue(images, "No test images found in test_data/")

        # Use only the first image to minimize API calls
        image_path = images[0]

        print(f"\nTesting image: {image_path.name}")

        # Read image
        image_bytes = image_path.read_bytes()
        mime_type, _ = mimetypes.guess_type(image_path)

        self.assertIsNotNone(mime_type)

        # Analyze image
        analysis = analyze_clothing_image(
            image_bytes=image_bytes,
            mime_type=mime_type
        )

        # Validate response
        self.assertIsInstance(analysis, ClothingAnalysis)

        self.assertTrue(analysis.name)
        self.assertTrue(analysis.category)
        self.assertTrue(analysis.subcategory)

        self.assertTrue(analysis.garment_roles)
        for role in analysis.garment_roles:
            self.assertIn(role, GARMENT_ROLE)

        self.assertTrue(analysis.primary_color.name)
        self.assertTrue(analysis.display_description)
        self.assertTrue(analysis.matching_description)

        self.assertGreaterEqual(analysis.confidence, 0)
        self.assertLessEqual(analysis.confidence, 1)

        # Print complete result
        print("\nAI Analysis:")
        print(analysis.model_dump_json(indent=2))


if __name__ == "__main__":
    unittest.main()