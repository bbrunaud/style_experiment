from typing import Literal, Optional

from pydantic import BaseModel, Field


class RGBColor(BaseModel):
    r: int = Field(ge=0, le=255)
    g: int = Field(ge=0, le=255)
    b: int = Field(ge=0, le=255)


class ColorInfo(BaseModel):
    name: str
    hex: str
    rgb: RGBColor
    coverage_percent: float = Field(ge=0, le=100)

GARMENT_ROLE = (
    "Top",
    "Layer",
    "Bottom",
    "Outerwear",
    "Footwear",
    "Accessory"
)

GarmentRole = Literal[
    "Top",
    "Layer",
    "Bottom",
    "Outerwear",
    "Footwear",
    "Accessory"
]

class ClothingAnalysis(BaseModel):

    # Identification
    name: str
    brand: str = "Unknown"
    category: str
    subcategory: str

    # Appearance
    primary_color: ColorInfo
    secondary_color: Optional[ColorInfo] = None
    pattern: str = "Solid"
    has_texture: bool = False

    # Classification
    garment_roles: list[GarmentRole] = Field(min_length=1)
    season: Literal["Winter", "Summer", "Both"]
    formality: Literal["Casual", "Smart Casual", "Formal"]

    # Description
    display_description: str
    matching_description: str

    # Recommendations
    style_tags: list[str] = Field(default_factory=list)
    occasions: list[str] = Field(default_factory=list)
    compatible_colors: list[str] = Field(default_factory=list)

    # Confidence
    confidence: float = Field(ge=0, le=1)