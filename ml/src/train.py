"""
Two-phase training script for NutriScan.

Phase 1: Frozen backbone, 10 epochs, lr=1e-3
Phase 2: Fine-tune top 40 MobileNetV2 layers, 20 epochs, lr=1e-4
"""
import argparse
import logging
import sys
from pathlib import Path

import tensorflow as tf

from .model import build_model, compile_model
from .dataset import build_dataset, load_nutrition_db
from .custom_callbacks import NutritionMAELogger

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def train(
    data_dir: str = "./data/processed",
    nutrition_db_path: str = "./data/nutrition_db.json",
    output_path: str = "./models/nutriscan_model.keras",
    batch_size: int = 32,
    phase1_epochs: int = 10,
    phase2_epochs: int = 20,
    tensorboard_log_dir: str = "./tensorboard_logs",
):
    logger.info("Loading nutrition database...")
    nutrition_db = load_nutrition_db(nutrition_db_path)

    logger.info("Building datasets...")
    train_ds = build_dataset(data_dir, nutrition_db, split="train", batch_size=batch_size)
    val_ds = build_dataset(data_dir, nutrition_db, split="val", batch_size=batch_size, augment_data=False)

    common_callbacks = [
        tf.keras.callbacks.TensorBoard(log_dir=tensorboard_log_dir, histogram_freq=1),
        tf.keras.callbacks.EarlyStopping(monitor="val_food_class_accuracy", patience=5, restore_best_weights=True),
        NutritionMAELogger(val_dataset=val_ds, log_dir=tensorboard_log_dir),
    ]

    # ── Phase 1: Frozen backbone ──────────────────────────────────────────────
    logger.info("Phase 1: training with frozen backbone...")
    model = build_model(freeze_backbone=True)
    model = compile_model(model, learning_rate=1e-3)
    model.summary()

    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=phase1_epochs,
        callbacks=common_callbacks,
    )

    # ── Phase 2: Fine-tune top 40 layers ────────────────────────────────────
    logger.info("Phase 2: fine-tuning top 40 backbone layers...")
    backbone = model.get_layer("mobilenetv2_1.00_224")
    backbone.trainable = True
    for layer in backbone.layers[:-40]:
        layer.trainable = False

    model = compile_model(model, learning_rate=1e-4)
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=phase2_epochs,
        callbacks=[
            *common_callbacks,
            tf.keras.callbacks.ModelCheckpoint(
                filepath=output_path,
                monitor="val_food_class_accuracy",
                save_best_only=True,
                verbose=1,
            ),
        ],
    )

    model.save(output_path)
    logger.info(f"Model saved to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train NutriScan model")
    parser.add_argument("--data-dir", default="./data/processed")
    parser.add_argument("--nutrition-db", default="./data/nutrition_db.json")
    parser.add_argument("--output", default="./models/nutriscan_model.keras")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--phase1-epochs", type=int, default=10)
    parser.add_argument("--phase2-epochs", type=int, default=20)
    parser.add_argument("--tb-log-dir", default="./tensorboard_logs")
    args = parser.parse_args()

    train(
        data_dir=args.data_dir,
        nutrition_db_path=args.nutrition_db,
        output_path=args.output,
        batch_size=args.batch_size,
        phase1_epochs=args.phase1_epochs,
        phase2_epochs=args.phase2_epochs,
        tensorboard_log_dir=args.tb_log_dir,
    )
