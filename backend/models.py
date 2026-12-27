import uuid

from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func

from database import Base


class WardrobeItem(Base):
    __tablename__ = "wardrobe_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=  uuid4)

    user_id = Column(UUID(as_uuid=True), nullable=True)

    name = Column(String, nullable=True)
    category = Column(String, nullable=False)
    subcategory = Column(String, nullable=True)
    primary_color = Column(String, nullable=True)
    secondary_color = Column(String, nullable=True)
    material = Column(String, nullable=True)
    pattern = Column(String, nullable=True)

    display_description = Column(Text, nullable=True)
    matching_description = Column(Text, nullable=True)

    attributes = Column(JSONB, nullable=False, default=dict)

    image_path = Column(Text, nullable=False)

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