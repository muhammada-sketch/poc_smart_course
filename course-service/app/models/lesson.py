"""
Lesson model for Course Management Service
Aligned with SmartCourse assignment - lines 70, 124-126

Lesson = individual learning unit with markdown content
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Lesson(Base):
    """
    Lesson model - represents individual lessons within modules

    Requirements from assignment (lines 124-126):
    - Add lesson content in Markdown
    - Upload/attach assets (PDF/video metadata mocked, stored as JSON)

    Content storage: Markdown text field
    Asset metadata: JSONB field for file references
    """
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)

    # Content in Markdown format (requirement line 70, 124)
    content = Column(Text, nullable=True)

    # Order determines sequence within module
    order = Column(Integer, default=0, nullable=False)

    # Asset metadata (requirement line 125-126)
    # Example: {"pdf": "file_id_123", "video": "video_id_456", "duration": 600}
    # Actual file storage is mocked/external
    asset_metadata = Column(JSON, default=dict)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    module = relationship("Module", back_populates="lessons")

    def __repr__(self):
        return f"<Lesson(id={self.id}, title={self.title}, module_id={self.module_id})>"
