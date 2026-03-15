"""
Evaluate a trained NutriScan model on the test split.
Reports: top-1 accuracy, top-5 accuracy, per-nutrient MAE, overall nutrition MAE.
"""
import argparse
import json
import logging
import numpy as np
import tensorflow as tf

from .custom_layers import AttentionPooling
from .custom_losses import CombinedNutriLoss
from .dataset import build_dataset, load_nutrition_db, CLASS_NAMES, NUM_CLASSES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

NUTRIENT_NAMES = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g"]


def evaluate(
    model_path: str = "./models/nutriscan_model.keras",
    data_dir: str = "./data/processed",
    nutrition_db_path: str = "./data/nutrition_db.json",
    batch_size: int = 32,
):
    logger.info(f"Loading model from {model_path}...")
    model = tf.keras.models.load_model(
        model_path,
        custom_objects={
            "AttentionPooling": AttentionPooling,
            "CombinedNutriLoss": CombinedNutriLoss,
        },
    )

    nutrition_db = load_nutrition_db(nutrition_db_path)
    test_ds = build_dataset(data_dir, nutrition_db, split="test", batch_size=batch_size, augment_data=False)

    all_class_true, all_class_pred = [], []
    all_nutri_true, all_nutri_pred = [], []

    for batch_x, (batch_class_true, batch_nutri_true) in test_ds:
        batch_class_pred, batch_nutri_pred = model.predict(batch_x, verbose=0)
        all_class_true.append(batch_class_true.numpy())
        all_class_pred.append(batch_class_pred)
        all_nutri_true.append(batch_nutri_true.numpy())
        all_nutri_pred.append(batch_nutri_pred)

    class_true = np.concatenate(all_class_true)
    class_pred = np.concatenate(all_class_pred)
    nutri_true = np.concatenate(all_nutri_true)
    nutri_pred = np.concatenate(all_nutri_pred)

    # Top-1 accuracy
    top1 = np.mean(np.argmax(class_true, axis=1) == np.argmax(class_pred, axis=1))
    # Top-5 accuracy
    top5_pred_idx = np.argsort(class_pred, axis=1)[:, -5:]
    true_idx = np.argmax(class_true, axis=1)
    top5 = np.mean([t in p for t, p in zip(true_idx, top5_pred_idx)])

    per_nutri_mae = np.mean(np.abs(nutri_true - nutri_pred), axis=0)
    overall_mae = float(np.mean(per_nutri_mae))

    results = {
        "top1_accuracy": round(float(top1), 4),
        "top5_accuracy": round(float(top5), 4),
        "nutrition_mae_overall": round(overall_mae, 4),
        "per_nutrient_mae": {
            name: round(float(v), 4) for name, v in zip(NUTRIENT_NAMES, per_nutri_mae)
        },
    }
    logger.info("Evaluation results:")
    logger.info(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", default="./models/nutriscan_model.keras")
    parser.add_argument("--data-dir", default="./data/processed")
    parser.add_argument("--nutrition-db", default="./data/nutrition_db.json")
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    evaluate(
        model_path=args.model_path,
        data_dir=args.data_dir,
        nutrition_db_path=args.nutrition_db,
        batch_size=args.batch_size,
    )
