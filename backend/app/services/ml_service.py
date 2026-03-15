"""
Singleton TensorFlow model loader with predict().
The model is loaded once at startup and reused for all requests.
"""
import logging
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

# Food-101 class names in alphabetical order (matches training label encoding)
FOOD_CLASSES = [
    "apple_pie", "baby_back_ribs", "baklava", "beef_carpaccio", "beef_tartare",
    "beet_salad", "beignets", "bibimbap", "bread_pudding", "breakfast_burrito",
    "bruschetta", "caesar_salad", "cannoli", "caprese_salad", "carrot_cake",
    "ceviche", "cheesecake", "cheese_plate", "chicken_curry", "chicken_quesadilla",
    "chicken_wings", "chocolate_cake", "chocolate_mousse", "churros", "clam_chowder",
    "club_sandwich", "crab_cakes", "creme_brulee", "croque_madame", "cup_cakes",
    "deviled_eggs", "donuts", "dumplings", "edamame", "eggs_benedict",
    "escargots", "falafel", "filet_mignon", "fish_and_chips", "foie_gras",
    "french_fries", "french_onion_soup", "french_toast", "fried_calamari", "fried_rice",
    "frozen_yogurt", "garlic_bread", "gnocchi", "greek_salad", "grilled_cheese_sandwich",
    "grilled_salmon", "guacamole", "gyoza", "hamburger", "hot_and_sour_soup",
    "hot_dog", "huevos_rancheros", "hummus", "ice_cream", "lasagna",
    "lobster_bisque", "lobster_roll_sandwich", "macaroni_and_cheese", "macarons", "miso_soup",
    "mussels", "nachos", "omelette", "onion_rings", "oysters",
    "pad_thai", "paella", "pancakes", "panna_cotta", "peking_duck",
    "pho", "pizza", "pork_chop", "poutine", "prime_rib",
    "pulled_pork_sandwich", "ramen", "ravioli", "red_velvet_cake", "risotto",
    "samosa", "sashimi", "scallops", "seaweed_salad", "shrimp_and_grits",
    "spaghetti_bolognese", "spaghetti_carbonara", "spring_rolls", "steak", "strawberry_shortcake",
    "sushi", "tacos", "takoyaki", "tiramisu", "tuna_tartare", "waffles",
]


class MLService:
    _instance: "MLService | None" = None

    def __init__(self):
        self._model = None
        self._loaded = False

    @classmethod
    def get_instance(cls) -> "MLService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def load_model(self, model_path: str) -> None:
        path = Path(model_path)
        if not path.exists():
            logger.warning(f"Model file not found at {model_path}. Running in demo mode.")
            self._loaded = False
            return

        try:
            import sys, pathlib
            # Allow imports from both Docker layout (/app/ml/src) and local dev (../../ml/src)
            for candidate in [
                pathlib.Path(model_path).parent.parent / "src",   # ml/src relative to model
                pathlib.Path(__file__).parents[4] / "ml" / "src", # repo root / ml / src
            ]:
                candidate_str = str(candidate.resolve())
                if candidate.exists() and candidate_str not in sys.path:
                    sys.path.insert(0, candidate_str)

            import tensorflow as tf
            from custom_layers import AttentionPooling       # noqa
            from custom_losses import CombinedNutriLoss      # noqa

            self._model = tf.keras.models.load_model(
                model_path,
                custom_objects={
                    "AttentionPooling": AttentionPooling,
                    "CombinedNutriLoss": CombinedNutriLoss,
                },
            )
            self._loaded = True
            logger.info(f"Model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def predict(self, image_array: np.ndarray) -> dict:
        """
        Returns dict with keys: food_class, confidence, nutrition (6 floats).
        Falls back to demo values when no model is loaded.
        """
        if not self._loaded or self._model is None:
            return self._demo_prediction()

        class_logits, nutrition_values = self._model.predict(image_array, verbose=0)
        class_idx = int(np.argmax(class_logits[0]))
        confidence = float(class_logits[0][class_idx])
        food_class = FOOD_CLASSES[class_idx] if class_idx < len(FOOD_CLASSES) else "unknown"
        nutrition = nutrition_values[0].tolist()

        return {
            "food_class": food_class,
            "confidence": confidence,
            "nutrition_raw": nutrition,  # [calories, protein, carbs, fat, fiber, sugar]
        }

    def _demo_prediction(self) -> dict:
        """Returns a realistic demo prediction when model is unavailable."""
        return {
            "food_class": "pizza",
            "confidence": 0.92,
            "nutrition_raw": [266.0, 11.0, 33.0, 10.0, 2.3, 3.6],
        }


ml_service = MLService.get_instance()
