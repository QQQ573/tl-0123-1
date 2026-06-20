from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Candidate
from schemas import CandidateCreate, CandidateUpdate, CandidateOut, PaginatedCandidates
from services.subject_validator import get_valid_combos

router = APIRouter(prefix="/api/candidates", tags=["考生档案"])


@router.get("/combos", response_model=list[str], summary="获取合法选科组合")
def list_combos():
    return get_valid_combos()


@router.get("", response_model=PaginatedCandidates, summary="分页检索考生")
def list_candidates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=500),
    batch_id: Optional[int] = Query(None),
    subject_combo: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Candidate).filter(Candidate.deleted_at.is_(None))

    if batch_id is not None:
        query = query.filter(Candidate.batch_id == batch_id)
    if subject_combo:
        query = query.filter(Candidate.subject_combo == subject_combo)
    if keyword:
        query = query.filter(
            (Candidate.exam_number.contains(keyword))
            | (Candidate.name.contains(keyword))
        )

    total = query.count()
    items = (
        query.order_by(Candidate.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedCandidates(
        total=total, page=page, page_size=page_size, items=items
    )


@router.get("/{candidate_id}", response_model=CandidateOut, summary="获取考生详情")
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    c = db.query(Candidate).filter(Candidate.id == candidate_id, Candidate.deleted_at.is_(None)).first()
    if not c:
        raise HTTPException(status_code=404, detail="考生不存在")
    return c


@router.post("", response_model=CandidateOut, status_code=201, summary="创建考生")
def create_candidate(data: CandidateCreate, db: Session = Depends(get_db)):
    existing = db.query(Candidate).filter(Candidate.exam_number == data.exam_number, Candidate.deleted_at.is_(None)).first()
    if existing:
        raise HTTPException(status_code=400, detail="考生号已存在")
    c = Candidate(**data.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/{candidate_id}", response_model=CandidateOut, summary="更新考生")
def update_candidate(candidate_id: int, data: CandidateUpdate, db: Session = Depends(get_db)):
    c = db.query(Candidate).filter(Candidate.id == candidate_id, Candidate.deleted_at.is_(None)).first()
    if not c:
        raise HTTPException(status_code=404, detail="考生不存在")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(c, key, value)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/{candidate_id}", summary="软删除考生")
def soft_delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    c = db.query(Candidate).filter(Candidate.id == candidate_id, Candidate.deleted_at.is_(None)).first()
    if not c:
        raise HTTPException(status_code=404, detail="考生不存在")
    c.deleted_at = datetime.now()
    db.commit()
    return {"message": "已软删除", "deleted_at": c.deleted_at.isoformat()}
