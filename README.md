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

- **Crop Identification (`/crop-identification`):** MobileNetV2 classifier supporting **17 vegetable classes** (`beans`, `beetroot`, `bitter_gourd`, `bottle_gourd`, `brinjal`, `cabbage`, `capsicum`, `carrot`, `cauliflower`, `chilli`, `cucumber`, `okra`, `potato`, `pumpkin`, `radish`, `spinach`, `tomato`) trained on a balanced `5,100`-image dataset (`300`/class), with a `45%` confidence threshold (`Unknown / Unsupported Image`), verified crop knowledge fields (soil profile, season, growing duration, harvesting period), manual crop selection fallback when identification fails, and Supabase logging (`crop_records`).
  - *Model Backups Preserved:* `machine_learning/models/backup_5class/` (original 5-class backup) and `machine_learning/models/backup_17class/` (current 17-class snapshot).
- **Rule-Based Cultivation, Irrigation, Fertilizer & Pest/Disease Reference Advisory (`/`):** Deterministic agronomic guidelines (`recommendation_type: "rule_based"`, non-AI) distinguishing `Manually Selected Crop` vs `AI-Identified Crop`, including crop-specific soil preferences, growing duration, harvest period, cultivation steps, growth-stage irrigation schedules, fertilizer guidelines, and **common pest/disease reference information (symptoms & preventive measures — NOT image-based disease detection)**, persisted to `advisory_records`.
- **Coming Soon Dashboard Modules:** **Disease Detection**, **Soil Analysis**, **Crop Recommendation**, **Crop Growth Calendar**, **Market Analysis**, and **Farmer Assistant** are clearly marked **Coming Soon** with inline status feedback and no fabricated predictions.

## Known Limitations

- **Excluded Vegetables:** `onion`, `ridge_gourd` (`smooth_luffa` omitted), `peas`, and `sweet_corn` are not included until clean, accurately labelled datasets are available.
- **No Image-Based Disease Detection or Soil Lab Analysis:** Plant disease diagnosis from uploaded leaf photos and laboratory soil NPK/pH testing remain **Coming Soon**; current pest/disease guidance is crop-level reference documentation only.
- **Out-of-Distribution Studio Leaf Edge Case:** Unsupported PlantVillage studio gray-background leaves (such as archived `Grape`) can still cross-trigger `Tomato` (`98.27%`) due to background/leaf texture overlap, while field-style unsupported crops (such as `Maize`) are rejected below `45%` as `Unknown / Unsupported Image` with manual fallback.
- **Supabase RLS Scope:** Using the publishable `anon` key (`SUPABASE_KEY`), `POST /api/crop-identification` and `POST /api/advisory` persist records (`db_saved: true`), whereas `POST /api/users` and `GET /api/records/recent` return `403 forbidden` unless a server-side `SUPABASE_SERVICE_ROLE_KEY` or user authentication is configured.

## Held-Out Model Evaluation (`machine_learning/reports/crop_evaluation_report.json`)

Evaluated on **765 held-out test images** (`3,570` train / `765` validation / `765` test split; `45` test images per class):

- **Accuracy:** `97.25%` (`0.9725`, `744 / 765` correct)
- **Macro Precision:** `97.32%` | **Macro Recall:** `97.25%` | **Macro F1-Score:** `97.27%`

| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| `beans` | 100.00% | 100.00% | 100.00% | 45 |
| `beetroot` | 97.83% | 100.00% | 98.90% | 45 |
| `bitter_gourd` | 100.00% | 97.78% | 98.88% | 45 |
| `bottle_gourd` | 100.00% | 100.00% | 100.00% | 45 |
| `brinjal` | 100.00% | 100.00% | 100.00% | 45 |
| `cabbage` | 100.00% | 100.00% | 100.00% | 45 |
| `capsicum` | 83.33% | 88.89% | 86.02% | 45 |
| `carrot` | 100.00% | 100.00% | 100.00% | 45 |
| `cauliflower` | 97.83% | 100.00% | 98.90% | 45 |
| `chilli` | 100.00% | 95.56% | 97.73% | 45 |
| `cucumber` | 100.00% | 97.78% | 98.88% | 45 |
| `okra` | 97.78% | 97.78% | 97.78% | 45 |
| `potato` | 93.48% | 95.56% | 94.51% | 45 |
| `pumpkin` | 100.00% | 100.00% | 100.00% | 45 |
| `radish` | 100.00% | 100.00% | 100.00% | 45 |
| `spinach` | 91.30% | 93.33% | 92.31% | 45 |
| `tomato` | 92.86% | 86.67% | 89.66% | 45 |

- Raw datasets (including `datasets/vegetables_balanced/`, `datasets/raw_cache/`, archived `Maize`/`Grape`) and `.keras` model weights are excluded from Git via `.gitignore`; see [`datasets/ATTRIBUTION.md`](datasets/ATTRIBUTION.md) for dataset sources and licenses.
