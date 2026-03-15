"""
Custom Keras callback: NutritionMAELogger
Logs per-nutrient MAE on the validation set to TensorBoard after each epoch.
Nutrient order: [calories, protein_g, carbs_g, fat_g, fiber_g, sugar_g]
"""
import numpy as np
import tensorflow as tf

NUTRIENT_NAMES = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g"]


class NutritionMAELogger(tf.keras.callbacks.Callback):
    """
    At the end of every epoch, iterates the validation dataset and computes
    per-nutrient MAE for the nutrition regression head, then writes scalars
    to TensorBoard under the ``nutrition_mae/`` namespace.

    Args:
        val_dataset: A ``tf.data.Dataset`` yielding (image, (class_label, nutrition)) tuples.
        log_dir:     TensorBoard log directory.
    """

    def __init__(self, val_dataset: tf.data.Dataset, log_dir: str = "./tensorboard_logs"):
        super().__init__()
        self.val_dataset = val_dataset
        self.writer = tf.summary.create_file_writer(log_dir + "/nutrition_mae")

    def on_epoch_end(self, epoch: int, logs=None):
        all_true = []
        all_pred = []

        for batch_x, (_, batch_nutri_true) in self.val_dataset:
            _, batch_nutri_pred = self.model.predict(batch_x, verbose=0)
            all_true.append(batch_nutri_true.numpy())
            all_pred.append(batch_nutri_pred)

        all_true = np.concatenate(all_true, axis=0)
        all_pred = np.concatenate(all_pred, axis=0)
        per_nutrient_mae = np.mean(np.abs(all_true - all_pred), axis=0)

        with self.writer.as_default():
            for name, value in zip(NUTRIENT_NAMES, per_nutrient_mae):
                tf.summary.scalar(f"nutrition_mae/{name}", data=value, step=epoch)
        self.writer.flush()

        if logs is not None:
            for name, value in zip(NUTRIENT_NAMES, per_nutrient_mae):
                logs[f"val_nutri_mae_{name}"] = float(value)
