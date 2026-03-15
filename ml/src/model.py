"""
NutriScan multi-task model.

Architecture:
  Input (224,224,3)
  → Rescaling [0,1] (built-in normalization)
  → MobileNetV2 backbone (pretrained ImageNet, initially frozen)
  → GlobalAveragePooling2D
  → AttentionPooling (custom SE gate)
  → Dense(512, relu) → Dropout(0.4)
  → Head A: Dense(101, softmax)       — food classification
  → Head B: Dense(256)→Dense(128)→Dense(6, relu)  — nutrition regression
"""
import tensorflow as tf
from .custom_layers import AttentionPooling

NUM_CLASSES = 101
NUM_NUTRIENTS = 6


def build_model(freeze_backbone: bool = True) -> tf.keras.Model:
    inputs = tf.keras.Input(shape=(224, 224, 3), name="image_input")

    # Normalization: pixel [0,255] → [0,1]  (model is self-contained)
    x = tf.keras.layers.Rescaling(scale=1.0 / 255.0, name="normalization")(inputs)

    # Backbone
    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet",
    )
    backbone.trainable = not freeze_backbone
    x = backbone(x, training=not freeze_backbone)

    # Pooling + Attention
    x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(x)
    x = AttentionPooling(reduction_ratio=16, name="attention_pooling")(x)

    # Shared dense stem
    x = tf.keras.layers.Dense(512, activation="relu", name="shared_dense")(x)
    x = tf.keras.layers.Dropout(0.4, name="shared_dropout")(x)

    # Head A — classification
    food_output = tf.keras.layers.Dense(
        NUM_CLASSES, activation="softmax", name="food_class"
    )(x)

    # Head B — nutrition regression
    y = tf.keras.layers.Dense(256, activation="relu", name="nutri_dense1")(x)
    y = tf.keras.layers.Dense(128, activation="relu", name="nutri_dense2")(y)
    nutrition_output = tf.keras.layers.Dense(
        NUM_NUTRIENTS, activation="relu", name="nutrition"  # relu ensures ≥0
    )(y)

    model = tf.keras.Model(
        inputs=inputs,
        outputs=[food_output, nutrition_output],
        name="NutriScan",
    )
    return model


def compile_model(model: tf.keras.Model, learning_rate: float = 1e-3) -> tf.keras.Model:
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss={
            "food_class": tf.keras.losses.CategoricalCrossentropy(),
            "nutrition": tf.keras.losses.MeanAbsoluteError(),
        },
        loss_weights={"food_class": 1.0, "nutrition": 0.5},
        metrics={
            "food_class": [
                tf.keras.metrics.CategoricalAccuracy(name="accuracy"),
                tf.keras.metrics.TopKCategoricalAccuracy(k=5, name="top5_accuracy"),
            ],
            "nutrition": [tf.keras.metrics.MeanAbsoluteError(name="mae")],
        },
    )
    return model
