from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    duration_weeks = Column(Integer, nullable=False, default=4)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")
