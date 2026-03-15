from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..database import get_db
from ..models.scan import ScanHistory
from ..schemas.analytics import DailyScanItem, FoodDistributionItem, SummaryResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=SummaryResponse)
def get_summary(db: Session = Depends(get_db)):
    total_scans = db.query(func.count(ScanHistory.id)).scalar() or 0
    unique_foods = db.query(func.count(func.distinct(ScanHistory.food_class))).scalar() or 0

    today = date.today()
    daily_scan_count = (
        db.query(func.count(ScanHistory.id))
        .filter(func.date(ScanHistory.scanned_at) == today)
        .scalar()
        or 0
    )

    top_food_row = (
        db.query(ScanHistory.food_class, func.count(ScanHistory.id).label("cnt"))
        .group_by(ScanHistory.food_class)
        .order_by(desc("cnt"))
        .first()
    )
    most_scanned_food = top_food_row[0] if top_food_row else None

    return SummaryResponse(
        total_scans=total_scans,
        unique_foods=unique_foods,
        daily_scan_count=daily_scan_count,
        most_scanned_food=most_scanned_food,
    )


@router.get("/food-distribution", response_model=list[FoodDistributionItem])
def get_food_distribution(limit: int = 20, db: Session = Depends(get_db)):
    rows = (
        db.query(ScanHistory.food_class, func.count(ScanHistory.id).label("count"))
        .group_by(ScanHistory.food_class)
        .order_by(desc("count"))
        .limit(limit)
        .all()
    )
    return [FoodDistributionItem(food_class=r[0], count=r[1]) for r in rows]


@router.get("/daily-scans", response_model=list[DailyScanItem])
def get_daily_scans(days: int = 30, db: Session = Depends(get_db)):
    rows = (
        db.query(
            func.date(ScanHistory.scanned_at).label("date"),
            func.count(ScanHistory.id).label("count"),
        )
        .group_by(func.date(ScanHistory.scanned_at))
        .order_by("date")
        .limit(days)
        .all()
    )
    return [DailyScanItem(date=str(r[0]), count=r[1]) for r in rows]
