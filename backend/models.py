from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    exam_number = Column(String(32), unique=True, nullable=False, index=True)
    name = Column(String(64), nullable=False)
    subject_combo = Column(String(32), nullable=False)
    residency = Column(String(32), nullable=False)
    photo_filename = Column(String(256), nullable=True)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    batch = relationship("Batch", back_populates="candidates")


class Batch(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    exam_date = Column(String(32), nullable=False)
    exam_center = Column(String(128), nullable=False)
    payment_status = Column(String(16), default="未缴费")
    photo_review_status = Column(String(16), default="待审核")
    created_at = Column(DateTime, default=datetime.now)
    deleted_at = Column(DateTime, nullable=True)

    candidates = relationship("Candidate", back_populates="batch")
