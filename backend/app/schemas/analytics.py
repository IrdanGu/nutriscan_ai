from pydantic import BaseModel


class SummaryResponse(BaseModel):
    total_scans: int
    unique_foods: int
    daily_scan_count: int
    most_scanned_food: str | None


class FoodDistributionItem(BaseModel):
    food_class: str
    count: int


class DailyScanItem(BaseModel):
    date: str
    count: int
