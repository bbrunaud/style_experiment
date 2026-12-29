import json

from schemas import ClothingAnalysis, GARMENT_ROLE
from services.gemini_client import generate_structured_response


PROMPT = f"""
Analyze the clothing item in the provided image.

Identify its attributes for a personal men's wardrobe assistant.

GARMENT ROLES
Identify all roles that reasonably apply to this garment.
Choose one or more values from this list:

{", ".join(GARMENT_ROLE)}

Examples:
- T-shirt: ["Top"]
- Polo shirt: ["Top"]
- Sweater: ["Top", "Layer"]
- Cardigan: ["Layer"]
- Blazer: ["Layer"]
- Winter coat: ["Outerwear", "Layer"]
- Jeans: ["Bottom"]
- Sneakers: ["Footwear"]

A garment may have multiple roles.

BRAND
Only identify a brand if its name or logo is visible.
Otherwise return "Unknown".

COLORS
Estimate the dominant colors, including their names,
HEX values, RGB values, and approximate coverage percentages.
RGB values are estimates based on the image.

DESCRIPTIONS
- display_description: A concise description for displaying in the gallery.
- matching_description: A more detailed description useful for matching
  this item with other garments.

Return all attributes according to the provided JSON schema.
"""


def analyze_clothing_image(
    image_bytes: bytes,
    mime_type: str
) -> ClothingAnalysis:

    response_text = generate_structured_response(
        image_bytes=image_bytes,
        mime_type=mime_type,
        prompt=PROMPT,
        response_schema=ClothingAnalysis.model_json_schema()
    )

    data = json.loads(response_text)

    return ClothingAnalysis.model_validate(data)