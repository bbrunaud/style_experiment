import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    ARRAY
)   
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func

from database import Base


class AppUser(Base):
    __tablename__ = "app_users"

    id = Column(UUID(as_uuid=True), primary_key=True)
    username = Column(String, nullable=False, unique=True)
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )


class WardrobeItem(Base):
    __tablename__ = "wardrobe_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("app_users.id"),
        nullable=False
    )

    # Identification
    name = Column(String, nullable=True)
    brand = Column(String, nullable=False, default="Unknown")
    category = Column(String, nullable=False)
    subcategory = Column(String, nullable=True)

    # Appearance
    primary_color = Column(String, nullable=True)
    secondary_color = Column(String, nullable=True)
    material = Column(String, nullable=True)
    pattern = Column(String, nullable=True)
    has_texture = Column(Boolean, nullable=True)

    # Classification
    garment_roles = Column(ARRAY(String), nullable=False, default=list)
    season = Column(String, nullable=True)
    formality = Column(String, nullable=True)

    # Descriptions
    display_description = Column(Text, nullable=True)
    matching_description = Column(Text, nullable=True)

    # Complete AI analysis
    attributes = Column(JSONB, nullable=False, default=dict)

    # Image
    image_path = Column(Text, nullable=False)

    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )