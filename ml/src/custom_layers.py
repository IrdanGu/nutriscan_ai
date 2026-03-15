"""
Custom Keras layer: AttentionPooling
Implements channel-wise squeeze-and-excitation attention gate applied
after GlobalAveragePooling to recalibrate feature map importance.
"""
import tensorflow as tf


@tf.keras.utils.register_keras_serializable(package="NutriScan")
class AttentionPooling(tf.keras.layers.Layer):
    """
    Squeeze-and-Excitation attention gate.

    Args:
        reduction_ratio: Factor to reduce channels in the bottleneck.
        **kwargs: Passed to tf.keras.layers.Layer.
    """

    def __init__(self, reduction_ratio: int = 16, **kwargs):
        super().__init__(**kwargs)
        self.reduction_ratio = reduction_ratio
        self._squeeze = None
        self._excite = None

    def build(self, input_shape):
        channels = input_shape[-1]
        bottleneck = max(1, channels // self.reduction_ratio)

        self._squeeze = tf.keras.layers.Dense(
            bottleneck, activation="relu", use_bias=False, name="se_squeeze"
        )
        self._excite = tf.keras.layers.Dense(
            channels, activation="sigmoid", use_bias=False, name="se_excite"
        )
        super().build(input_shape)

    def call(self, inputs, training=None):
        # inputs: (batch, channels) — already pooled
        attention = self._squeeze(inputs)
        attention = self._excite(attention)  # (batch, channels)
        return inputs * attention

    def get_config(self):
        config = super().get_config()
        config["reduction_ratio"] = self.reduction_ratio
        return config
