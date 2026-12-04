# AgriSense AI

Crop identification, rule-based cultivation/irrigation/fertilizer advisory, and Supabase record persistence built with Flask, HTML/CSS/JS, and TensorFlow MobileNetV2.

## Project Structure

- `frontend/` — Dashboard (`/`), Crop Identification page (`/crop-identification`), styles, and client scripts
- `backend/` — Flask app (`app.py`), rule-based advisory (`advisory.py`), crop inference blueprint (`crop_identification.py`), and Supabase client (`supabase_client.py`)
- `machine_learning/` — MobileNetV2 training/evaluation scripts, saved model metadata (`models/`), and `crop_knowledge.json`
- `database/` — Supabase PostgreSQL schema (`supabase_schema.sql`) and setup guide
- `datasets/` — Dataset attribution (`ATTRIBUTION.md`) and 11-vegetable expansion audit (`DATASET_STATUS_11_VEGETABLES.md`)

## Local Installation & Run

```powershell
# 1. Create and activate virtual environment (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install backend + Supabase dependencies
pip install -r requirements.txt

# 3. Install ML dependencies (required for AI Crop Identification)
pip install -r requirements-ml.txt

# 4. Configure environment variables
Copy-Item .env.example .env
# Edit .env with your SUPABASE_URL, SUPABASE_KEY, and SECRET_KEY

# 5. Start the Flask server
python backend/app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Supabase Setup

1. Run [`database/supabase_schema.sql`](database/supabase_schema.sql) in your Supabase **SQL Editor** to create `users`, `crop_records`, and `advisory_records`.
2. Add `SUPABASE_URL` and `SUPABASE_KEY` to your local `.env` file (never commit `.env`).
3. Verify live connectivity at `GET http://127.0.0.1:5000/api/supabase/status`.
   > Without `.env` credentials, the dashboard, rule-based advisory, and AI inference still work locally (`db_saved: false`).

## Key Endpoints

- `GET /` — Advisory dashboard
- `GET /crop-identification` — Crop identification UI
- `GET /api/health` — Backend and Supabase configuration status
- `GET /api/supabase/status` — Live Supabase connection check
- `POST /api/users` — Create a user profile in `users`
- `GET /api/records/recent` — Recent rows from `crop_records` and `advisory_records`
- `GET /api/advisory/options` & `POST /api/advisory` — Rule-based agronomic advisory (non-AI)
- `GET /api/crop-identification/status` & `POST /api/crop-identification` — MobileNetV2 crop classification

## Features & Current Status

- **Crop Identification (`/crop-identification`):** MobileNetV2 classifier supporting **5 classes** (`grape`, `maize`, `pepper`, `potato`, `tomato`) trained on PlantVillage (CC BY-SA 3.0) + PlantDoc (CC BY 4.0), with optional prediction logging to Supabase (`crop_records`).
- **Rule-Based Cultivation, Irrigation & Fertilizer Advisory (`/`):** Deterministic agronomic guidelines (`recommendation_type: "rule_based"`, non-AI) with Supabase persistence (`advisory_records`).
- **Disease Detection:** Marked **Coming Soon** in the dashboard (no verified model trained yet).
- **Soil Analysis:** Marked **Coming Soon** in the dashboard (no soil lab/sensor integration yet).

## Held-Out Model Evaluation (`machine_learning/reports/crop_evaluation_report.json`)

Evaluated on **150 held-out test images** (`850` train / `150` test split, `30` test images per class):

- **Accuracy:** `86.67%` (`0.8667`)
- **Macro Precision:** `87.02%` (`0.8702`) | **Macro Recall:** `86.67%` (`0.8667`) | **Macro F1-Score:** `86.65%` (`0.8665`)

| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| `grape` | 96.55% | 93.33% | 94.92% | 30 |
| `maize` | 100.00% | 96.67% | 98.31% | 30 |
| `pepper` | 80.65% | 83.33% | 81.97% | 30 |
| `potato` | 77.14% | 90.00% | 83.08% | 30 |
| `tomato` | 80.77% | 70.00% | 75.00% | 30 |

- Raw datasets (including archived `Maize` and `Grape` under `datasets/non_vegetable_archive/`) and `.keras` model weights are excluded from Git via `.gitignore`. See [`datasets/DATASET_STATUS_11_VEGETABLES.md`](datasets/DATASET_STATUS_11_VEGETABLES.md) for the 11-vegetable expansion audit.
