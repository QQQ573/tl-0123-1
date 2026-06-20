from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator
from services.subject_validator import validate_subject_combo


class CandidateCreate(BaseModel):
    exam_number: str
    name: str
    subject_combo: str
    residency: str
    batch_id: Optional[int] = None

    @field_validator("subject_combo")
    @classmethod
    def check_subject_combo(cls, v):
        if not validate_subject_combo(v):
            raise ValueError(f"非法选科组合: {v}，须为3+1+2合法集合")
        return v


class CandidateUpdate(BaseModel):
    name: Optional[str] = None
    subject_combo: Optional[str] = None
    residency: Optional[str] = None
    batch_id: Optional[int] = None

    @field_validator("subject_combo")
    @classmethod
    def check_subject_combo(cls, v):
        if v is not None and not validate_subject_combo(v):
            raise ValueError(f"非法选科组合: {v}，须为3+1+2合法集合")
        return v


class CandidateOut(BaseModel):
    id: int
    exam_number: str
    name: str
    subject_combo: str
    residency: str
    photo_filename: Optional[str] = None
    batch_id: Optional[int] = None
    deleted_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class BatchCreate(BaseModel):
    name: str
    exam_date: str
    exam_center: str
    payment_status: str = "未缴费"
    photo_review_status: str = "待审核"


class BatchUpdate(BaseModel):
    name: Optional[str] = None
    exam_date: Optional[str] = None
    exam_center: Optional[str] = None
    payment_status: Optional[str] = None
    photo_review_status: Optional[str] = None


class BatchOut(BaseModel):
    id: int
    name: str
    exam_date: str
    exam_center: str
    payment_status: str
    photo_review_status: str
    created_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PaginatedCandidates(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[CandidateOut]


class PaginatedBatches(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[BatchOut]
