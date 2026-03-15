import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..schemas.scan import PaginatedScanHistory, ScanResponse
from ..services import scan_service
from ..services.ml_service import ml_service
from ..services.nutrition_service import nutrition_service
from ..utils.image_preprocessing import preprocess_image_bytes

router = APIRouter(prefix="/scan", tags=["scan"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


@router.post("", response_model=ScanResponse, status_code=status.HTTP_201_CREATED)
async def scan_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {file.content_type}",
        )

    image_bytes = await file.read()
    if len(image_bytes) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.MAX_FILE_SIZE_MB}MB limit.",
        )

    # Save uploaded image
    image_filename = f"{uuid.uuid4()}.jpg"
    image_path = settings.upload_path / image_filename
    async with aiofiles.open(image_path, "wb") as f:
        await f.write(image_bytes)

    # Preprocess & predict
    image_array = preprocess_image_bytes(image_bytes)
    prediction = ml_service.predict(image_array)

    # Resolve nutrition
    nutrition = nutrition_service.get_nutrition(
        prediction["food_class"], prediction["nutrition_raw"]
    )

    # Persist
    record = scan_service.create_scan(
        db=db,
        food_class=prediction["food_class"],
        confidence=prediction["confidence"],
        nutrition=nutrition,
        image_path=str(image_path),
    )

    return ScanResponse.from_orm_flat(record)


@router.get("/history", response_model=PaginatedScanHistory)
def get_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return scan_service.get_scan_history(db, page=page, page_size=page_size)


@router.get("/history/{scan_id}", response_model=ScanResponse)
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    record = scan_service.get_scan(db, scan_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Scan not found")
    return ScanResponse.from_orm_flat(record)


@router.delete("/history/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scan(scan_id: str, db: Session = Depends(get_db)):
    deleted = scan_service.delete_scan(db, scan_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Scan not found")
