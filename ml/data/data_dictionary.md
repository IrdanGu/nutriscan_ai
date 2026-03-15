# NutriScan Data Dictionary

## Dataset: Food-101

| Field | Type | Description |
|-------|------|-------------|
| image | JPEG | 512×512 (or smaller) food photo |
| class | string | One of 101 food categories (alphabetical order) |
| split | string | `train` / `val` / `test` |

**Source:** [Food-101 (Bossard et al., 2014)](https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/)
- 101,000 images across 101 classes
- 750 train + 250 test per class (we use 200 of test as val)

---

## nutrition_db.json schema

Per-class nutrition reference values per **100g serving** (USDA FoodData Central + Panganku estimates).

```json
{
  "food_class_name": {
    "calories":  float,   // kcal
    "protein_g": float,   // grams
    "carbs_g":   float,   // grams
    "fat_g":     float,   // grams
    "fiber_g":   float,   // grams
    "sugar_g":   float    // grams
  }
}
```

---

## scan_history table

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| food_class | VARCHAR(100) | Predicted food label |
| confidence | FLOAT | Softmax probability [0,1] |
| calories | FLOAT | kcal/100g |
| protein_g | FLOAT | g/100g |
| carbs_g | FLOAT | g/100g |
| fat_g | FLOAT | g/100g |
| fiber_g | FLOAT | g/100g |
| sugar_g | FLOAT | g/100g |
| image_path | VARCHAR(255) | Local path to uploaded image |
| scanned_at | DATETIME | UTC timestamp |
