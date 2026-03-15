import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime
from ..database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class ScanHistory(Base):
    __tablename__ = "scan_history"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    food_class = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    calories = Column(Float, nullable=False)
    protein_g = Column(Float, nullable=False)
    carbs_g = Column(Float, nullable=False)
    fat_g = Column(Float, nullable=False)
    fiber_g = Column(Float, nullable=False)
    sugar_g = Column(Float, nullable=False)
    image_path = Column(String(255), nullable=True)
    scanned_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
