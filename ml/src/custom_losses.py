"""
Custom Keras loss: CombinedNutriLoss
Combines categorical cross-entropy (classification) and MAE (nutrition regression)
into a single weighted scalar for multi-task learning.
"""
import tensorflow as tf


@tf.keras.utils.register_keras_serializable(package="NutriScan")
class CombinedNutriLoss(tf.keras.losses.Loss):
    """
    alpha * CategoricalCrossentropy(y_class_true, y_class_pred)
    + beta  * MAE(y_nutri_true, y_nutri_pred)

    Used only when computing a combined scalar loss externally.
    Each head is also compiled with its own loss in the multi-output model.

    Args:
        alpha: Weight for classification loss.
        beta:  Weight for nutrition regression loss.
    """

    def __init__(self, alpha: float = 1.0, beta: float = 0.5, **kwargs):
        super().__init__(**kwargs)
        self.alpha = alpha
        self.beta = beta
        self._cce = tf.keras.losses.CategoricalCrossentropy()
        self._mae = tf.keras.losses.MeanAbsoluteError()

    def call(self, y_true, y_pred):
        # y_true / y_pred are expected to be tuples: (class_labels, nutrition_values)
        # When used as a combined single-output loss, both halves must be concatenated.
        # Splitting point is determined at call time by y_true shape.
        n_class = tf.shape(y_true)[-1] - 6  # last 6 dims are nutrition
        y_class_true = y_true[..., :n_class]
        y_nutri_true = y_true[..., n_class:]
        y_class_pred = y_pred[..., :n_class]
        y_nutri_pred = y_pred[..., n_class:]

        loss_class = self._cce(y_class_true, y_class_pred)
        loss_nutri = self._mae(y_nutri_true, y_nutri_pred)
        return self.alpha * loss_class + self.beta * loss_nutri

    def get_config(self):
        config = super().get_config()
        config.update({"alpha": self.alpha, "beta": self.beta})
        return config
