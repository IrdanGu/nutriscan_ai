"""
Maps ML prediction → structured nutrition data using nutrition_db.json.
When ML regression values are available they are used; otherwise the DB provides defaults.
"""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class NutritionService:
    _instance: "NutritionService | None" = None

    def __init__(self):
        self._db: dict = {}

    @classmethod
    def get_instance(cls) -> "NutritionService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def load_db(self, db_path: str) -> None:
        path = Path(db_path)
        if not path.exists():
            logger.warning(f"nutrition_db.json not found at {db_path}. Using empty DB.")
            return
        with open(path) as f:
            self._db = json.load(f)
        logger.info(f"Nutrition DB loaded: {len(self._db)} entries")

    def get_nutrition(self, food_class: str, nutrition_raw: list[float]) -> dict:
        """
        Merge ML regression output with DB fallback.
        nutrition_raw: [calories, protein, carbs, fat, fiber, sugar]
        """
        db_entry = self._db.get(food_class, {})

        def _val(idx: int, key: str, default: float = 0.0) -> float:
            if len(nutrition_raw) > idx and nutrition_raw[idx] > 0:
                return round(float(nutrition_raw[idx]), 2)
            return round(float(db_entry.get(key, default)), 2)

        return {
            "calories": _val(0, "calories", 200.0),
            "protein_g": _val(1, "protein_g", 5.0),
            "carbs_g": _val(2, "carbs_g", 25.0),
            "fat_g": _val(3, "fat_g", 8.0),
            "fiber_g": _val(4, "fiber_g", 2.0),
            "sugar_g": _val(5, "sugar_g", 3.0),
        }


nutrition_service = NutritionService.get_instance()
