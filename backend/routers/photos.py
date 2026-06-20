import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models import Candidate
from services.photo_validator import validate_photo, PhotoValidationError

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

router = APIRouter(prefix="/api/photos", tags=["证件照上传"])


@router.post("/upload/{candidate_id}", summary="上传证件照")
def upload_photo(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    c = db.query(Candidate).filter(Candidate.id == candidate_id, Candidate.deleted_at.is_(None)).first()
    if not c:
        raise HTTPException(status_code=404, detail="考生不存在")

    allowed_types = {"image/jpeg", "image/png", "image/jpg"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 格式")

    try:
        contents = validate_photo(file)
    except PhotoValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)

    ext = Path(file.filename).suffix if file.filename else ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = UPLOAD_DIR / filename

    with open(filepath, "wb") as f:
        f.write(contents)

    if c.photo_filename:
        old_path = UPLOAD_DIR / c.photo_filename
        if old_path.exists():
            os.remove(old_path)

    c.photo_filename = filename
    db.commit()

    return {"message": "上传成功", "photo_filename": filename}
