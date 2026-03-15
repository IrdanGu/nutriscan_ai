# NutriScan

AI-powered food nutrition analysis. Upload a food photo → get a detailed macro breakdown.

**Dicoding / DBS Foundation Coding Camp 2026 — Capstone Project**

---

## Architecture

| Layer | Tech | Port |
|-------|------|------|
| ML Model | TensorFlow 2.16 + MobileNetV2 | — |
| Backend API | FastAPI + SQLAlchemy | 8000 |
| Frontend | React + Vite + Tailwind | 5173 |
| Analytics | Streamlit | 8501 |

---

## Quick Start

### 1. Train the model (optional — skip to run in demo mode)

```bash
cd ml
pip install -r requirements.txt

# Download Food-101 via Kaggle
kaggle datasets download -d dansbecker/food-101 -p data/raw/ --unzip

# Preprocess: run notebook 02, or
python -c "
import sys; sys.path.insert(0, '.')
# See notebooks/02_data_preprocessing.ipynb
"

# Train
python -m src.train \
  --data-dir ./data/processed \
  --nutrition-db ./data/nutrition_db.json \
  --output ./models/nutriscan_model.keras \
  --phase1-epochs 10 --phase2-epochs 20

# Evaluate
python -m src.evaluate --model-path ./models/nutriscan_model.keras
```

### 2. Backend

```bash
cd backend
pip install -r requirements.txt

# Copy env
cp ../.env.example .env
# Edit MODEL_PATH and NUTRITION_DB_PATH as needed

uvicorn app.main:app --reload
# → http://localhost:8000
# → http://localhost:8000/docs  (Swagger UI)
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

### 4. Dashboard

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
# → http://localhost:8501
```

### 5. Docker Compose (all services)

```bash
# Put the trained model at ml/models/nutriscan_model.keras first
docker-compose up --build
```

---

## ML Model

**Multi-task learning** — single forward pass, two outputs:
- **Head A**: 101-class food classification (softmax)
- **Head B**: 6-value nutrition regression (relu — ensures ≥0)

**Custom components (capstone requirements):**
| Component | Type | Description |
|-----------|------|-------------|
| `AttentionPooling` | Custom Layer | Channel-wise SE attention gate |
| `CombinedNutriLoss` | Custom Loss | `α·CCE + β·MAE` |
| `NutritionMAELogger` | Custom Callback | Per-nutrient MAE → TensorBoard |

**Training phases:**
1. Frozen backbone, lr=1e-3, 10 epochs
2. Fine-tune top 40 MobileNetV2 layers, lr=1e-4, 20 epochs

Target: **≥85% top-1 accuracy** on Food-101 test set.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/scan` | Upload image → inference → save |
| `GET`  | `/api/v1/scan/history` | Paginated history |
| `GET`  | `/api/v1/scan/history/{id}` | Single scan |
| `DELETE` | `/api/v1/scan/history/{id}` | Delete scan |
| `GET`  | `/api/v1/analytics/summary` | KPI summary |
| `GET`  | `/api/v1/analytics/food-distribution` | Per-class scan counts |
| `GET`  | `/api/v1/analytics/daily-scans` | Time-series |
| `GET`  | `/health` | `{status, model_loaded}` |

Interactive docs: `http://localhost:8000/docs`

---

## Project Structure

```
NutriScan/
├── backend/          # FastAPI service
├── ml/               # TF model, notebooks, training scripts
│   ├── src/          # model, dataset, custom layers/losses/callbacks
│   ├── notebooks/    # 4 exploration→training→evaluation notebooks
│   └── data/         # nutrition_db.json (USDA/Panganku, 101 classes)
├── frontend/         # React + Vite + Tailwind SPA
├── dashboard/        # Streamlit analytics
└── docker-compose.yml
```

---

## Dataset

**Food-101** — 101,000 images across 101 food categories.
- Bossard et al., 2014 · [ETH Zurich](https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/)
- Nutrition data from USDA FoodData Central + Panganku (`ml/data/nutrition_db.json`)
