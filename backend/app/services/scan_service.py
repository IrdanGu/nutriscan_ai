import math
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from ..models.scan import ScanHistory
from ..schemas.scan import ScanResponse, PaginatedScanHistory


def create_scan(db: Session, food_class: str, confidence: float,
                nutrition: dict, image_path: str | None) -> ScanHistory:
    record = ScanHistory(
        food_class=food_class,
        confidence=confidence,
        calories=nutrition["calories"],
        protein_g=nutrition["protein_g"],
        carbs_g=nutrition["carbs_g"],
        fat_g=nutrition["fat_g"],
        fiber_g=nutrition["fiber_g"],
        sugar_g=nutrition["sugar_g"],
        image_path=image_path,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_scan(db: Session, scan_id: str) -> ScanHistory | None:
    return db.query(ScanHistory).filter(ScanHistory.id == scan_id).first()


def get_scan_history(db: Session, page: int = 1, page_size: int = 10) -> PaginatedScanHistory:
    total = db.query(func.count(ScanHistory.id)).scalar()
    total_pages = math.ceil(total / page_size) if total else 1
    items = (
        db.query(ScanHistory)
        .order_by(desc(ScanHistory.scanned_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedScanHistory(
        items=[ScanResponse.from_orm_flat(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def delete_scan(db: Session, scan_id: str) -> bool:
    record = get_scan(db, scan_id)
    if record is None:
        return False
    db.delete(record)
    db.commit()
    return True
