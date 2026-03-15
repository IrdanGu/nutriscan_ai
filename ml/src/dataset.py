"""
tf.data pipeline for Food-101.
Expects data laid out as:
  processed/{split}/{class_name}/*.jpg

Labels are derived from sorted class-directory names (alphabetical).
Nutrition labels are looked up from nutrition_db.json.
"""
import json
import pathlib
import tensorflow as tf

IMAGE_SIZE = (224, 224)
AUTOTUNE = tf.data.AUTOTUNE

# Alphabetically sorted Food-101 class names (same order as in ml_service.py)
CLASS_NAMES = sorted([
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
])
CLASS_TO_IDX = {name: idx for idx, name in enumerate(CLASS_NAMES)}
NUM_CLASSES = len(CLASS_NAMES)


def load_nutrition_db(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def decode_image(file_path: tf.Tensor) -> tf.Tensor:
    raw = tf.io.read_file(file_path)
    image = tf.image.decode_jpeg(raw, channels=3)
    image = tf.image.resize(image, IMAGE_SIZE)
    image = tf.cast(image, tf.float32) / 255.0
    return image


def augment(image: tf.Tensor) -> tf.Tensor:
    image = tf.image.random_flip_left_right(image)
    image = tf.image.random_brightness(image, max_delta=0.2)
    image = tf.image.random_contrast(image, lower=0.8, upper=1.2)
    image = tf.image.random_saturation(image, lower=0.8, upper=1.2)
    image = tf.image.random_hue(image, max_delta=0.1)
    image = tf.clip_by_value(image, 0.0, 1.0)
    return image


def build_dataset(
    data_dir: str,
    nutrition_db: dict,
    split: str = "train",
    batch_size: int = 32,
    augment_data: bool = True,
) -> tf.data.Dataset:
    data_path = pathlib.Path(data_dir) / split
    file_paths, class_labels, nutrition_labels = [], [], []

    for class_name in CLASS_NAMES:
        class_dir = data_path / class_name
        if not class_dir.exists():
            continue
        class_idx = CLASS_TO_IDX[class_name]
        nutri = nutrition_db.get(class_name, {})
        nutri_vec = [
            float(nutri.get("calories", 200.0)),
            float(nutri.get("protein_g", 5.0)),
            float(nutri.get("carbs_g", 25.0)),
            float(nutri.get("fat_g", 8.0)),
            float(nutri.get("fiber_g", 2.0)),
            float(nutri.get("sugar_g", 3.0)),
        ]
        for fp in class_dir.glob("*.jpg"):
            file_paths.append(str(fp))
            class_labels.append(class_idx)
            nutrition_labels.append(nutri_vec)

    path_ds = tf.data.Dataset.from_tensor_slices(file_paths)
    class_ds = tf.data.Dataset.from_tensor_slices(
        tf.one_hot(class_labels, NUM_CLASSES)
    )
    nutri_ds = tf.data.Dataset.from_tensor_slices(nutrition_labels)

    image_ds = path_ds.map(decode_image, num_parallel_calls=AUTOTUNE)

    if augment_data and split == "train":
        image_ds = image_ds.map(augment, num_parallel_calls=AUTOTUNE)

    ds = tf.data.Dataset.zip((image_ds, (class_ds, nutri_ds)))

    if split == "train":
        ds = ds.shuffle(buffer_size=5000, seed=42)

    ds = ds.batch(batch_size).prefetch(AUTOTUNE)
    return ds
