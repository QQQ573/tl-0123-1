from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Batch
from schemas import BatchCreate, BatchUpdate, BatchOut, PaginatedBatches

router = APIRouter(prefix="/api/batches", tags=["报名批次"])


@router.get("", response_model=PaginatedBatches, summary="分页检索批次")
def list_batches(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=500),
    payment_status: Optional[str] = Query(None),
    photo_review_status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Batch).filter(Batch.deleted_at.is_(None))
    if payment_status:
        query = query.filter(Batch.payment_status == payment_status)
    if photo_review_status:
        query = query.filter(Batch.photo_review_status == photo_review_status)

    total = query.count()
    items = (
        query.order_by(Batch.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedBatches(
        total=total, page=page, page_size=page_size, items=items
    )


@router.get("/{batch_id}", response_model=BatchOut, summary="获取批次详情")
def get_batch(batch_id: int, db: Session = Depends(get_db)):
    b = db.query(Batch).filter(Batch.id == batch_id, Batch.deleted_at.is_(None)).first()
    if not b:
        raise HTTPException(status_code=404, detail="批次不存在")
    return b


@router.post("", response_model=BatchOut, status_code=201, summary="创建批次")
def create_batch(data: BatchCreate, db: Session = Depends(get_db)):
    b = Batch(**data.model_dump())
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


@router.put("/{batch_id}", response_model=BatchOut, summary="更新批次")
def update_batch(batch_id: int, data: BatchUpdate, db: Session = Depends(get_db)):
    b = db.query(Batch).filter(Batch.id == batch_id, Batch.deleted_at.is_(None)).first()
    if not b:
        raise HTTPException(status_code=404, detail="批次不存在")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(b, key, value)
    db.commit()
    db.refresh(b)
    return b


@router.delete("/{batch_id}", summary="软删除批次")
def soft_delete_batch(batch_id: int, db: Session = Depends(get_db)):
    b = db.query(Batch).filter(Batch.id == batch_id, Batch.deleted_at.is_(None)).first()
    if not b:
        raise HTTPException(status_code=404, detail="批次不存在")
    b.deleted_at = datetime.now()
    db.commit()
    return {"message": "已软删除", "deleted_at": b.deleted_at.isoformat()}
