from datetime import datetime
from pydantic import BaseModel, UUID4, Field


class NutritionResult(BaseModel):
    calories: float = Field(..., ge=0, description="kcal per 100g")
    protein_g: float = Field(..., ge=0)
    carbs_g: float = Field(..., ge=0)
    fat_g: float = Field(..., ge=0)
    fiber_g: float = Field(..., ge=0)
    sugar_g: float = Field(..., ge=0)


class ScanResponse(BaseModel):
    id: str
    food_class: str
    confidence: float
    nutrition: NutritionResult
    image_path: str | None
    scanned_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_flat(cls, obj) -> "ScanResponse":
        return cls(
            id=obj.id,
            food_class=obj.food_class,
            confidence=obj.confidence,
            nutrition=NutritionResult(
                calories=obj.calories,
                protein_g=obj.protein_g,
                carbs_g=obj.carbs_g,
                fat_g=obj.fat_g,
                fiber_g=obj.fiber_g,
                sugar_g=obj.sugar_g,
            ),
            image_path=obj.image_path,
            scanned_at=obj.scanned_at,
        )


class PaginatedScanHistory(BaseModel):
    items: list[ScanResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
