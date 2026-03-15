import io
import numpy as np
from PIL import Image


TARGET_SIZE = (224, 224)


def preprocess_image_bytes(image_bytes: bytes) -> np.ndarray:
    """
    Convert raw image bytes → normalized float32 array of shape (1, 224, 224, 3).
    Pixel values are scaled to [0, 1].
    """
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize(TARGET_SIZE, Image.LANCZOS)
    arr = np.array(image, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0)  # (1, 224, 224, 3)
