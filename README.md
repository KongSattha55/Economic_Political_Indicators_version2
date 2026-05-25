# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Personal research project tracking economic development and political/governance indicators across countries. This is **version 2** — a clean-slate rebuild starting from a pre-merged master dataset. The predecessor had a full Python/PySpark ETL pipeline writing to Postgres; this version focuses on analysis, modeling, and a deployable demo.

## Repository Layout

```
.
├── data/
│   ├── raw/                   Original source CSVs/XLS files (7 data sources)
│   └── processed/             Merged master CSVs (source of truth for modeling)
├── src/
│   └── country_names.py       ISO3/Polity5/IMF code → readable name resolution
├── demo/                      Static HTML/CSS/JS dashboard (no Python at runtime)
│   ├── index.html / app.js / styles.css
│   ├── data.json              ← built by scripts/build_demo_data.py
│   ├── predict.html           GDP prediction UI
│   └── predict_api.py         Flask API serving /api/predict and /api/model-info
├── scripts/
│   └── build_demo_data.py     Rebuild demo/data.json from cleaned CSV
├── notebooks/
│   ├── train_rf_gdp.py        Train Random Forest and save model artifacts
│   └── *.ipynb                EDA, cleaning, feature engineering notebooks
├── models/                    Trained model artifacts (.joblib)
├── vercel.json                Vercel config (serves demo/ as static outputDirectory)
└── pyproject.toml             Declares Vercel entrypoint = demo/predict_api.py
```

## Commands

| Goal | Command |
|------|---------|
| Run prediction API locally | `python3 demo/predict_api.py` (default port 5050) or `python3 demo/predict_api.py --port 8080 --debug` |
| Serve static demo | `cd demo && python3 -m http.server 8000` → http://localhost:8000 |
| Rebuild demo/data.json | `python3 scripts/build_demo_data.py` |
| Retrain RF model | `cd notebooks && python3 train_rf_gdp.py` |
| Install deps | `pip install -r requirements.txt` |

## Architecture

### Two deployment targets

**Static demo** (`demo/index.html` + `demo/data.json`): Pure browser app. `vercel.json` sets `outputDirectory: "demo"` so Vercel serves it as a static site. `data.json` is pre-built from the cleaned CSV via `build_demo_data.py`.

**Prediction API** (`demo/predict_api.py`): Flask app with two routes:
- `GET /api/model-info` — returns feature metadata, medians, importances, model metrics
- `POST /api/predict` — accepts JSON feature values, returns `prediction_gdp_usd_bn`

On Vercel (serverless), `rf_gdp_model.joblib` is too large to commit, so it is downloaded from Vercel Blob on first request. Set the `MODEL_BLOB_URL` env var to the blob's public URL. The 5 smaller artifacts (`feature_columns`, `feature_medians`, `continents`, `top_importances`, `metrics`) are always committed.

### ML model

Random Forest trained in `notebooks/train_rf_gdp.py`. Target: `imf_gdp_usd_bn` shifted −3 years per country (i.e., forecasts GDP 3 years ahead). Features: 16 political indicators (WGI, V-Dem, Polity5) + 2 economic baselines (inflation, govt debt) + continent one-hot dummies. Missing values filled with training-set medians at inference time.

### Data architecture

`data/processed/Master_EconDev_PoliticalIndicators_cleaned.csv` — primary key `(country_code, year)`. Coverage is intentionally sparse: many country-year cells have nulls for some sources. Year range spans ~1789–2024 depending on source.

Country code normalization lives in `src/country_names.py`. Multiple coding systems are used across sources:
- ISO3: V-Dem, IMF WEO, WGI
- Legacy 3-letter codes: Polity5 (e.g. `GMY` for Germany), Freedom House
- Text names: UNDP HDI, Freedom House

`EXCLUDE_CODES` in `build_demo_data.py` removes IMF regional aggregates (suffix-Q codes) and a known Polity5/IMF collision (`MAE` → real Mauritius is `MUS`).

### Data sources (raw/)

| File | Source | Key column |
|------|--------|------------|
| `WGI_*.csv` (6 files) | World Bank Governance Indicators | ISO3, wide-to-long |
| `IMF_WEO_2024.csv` | IMF World Economic Outlook | `country` = ISO3 |
| `Freedom_House_FIW_2013-2025.csv` | Freedom House | `Country/Territory` text name |
| `Polity5.csv` | Polity5 | `scode` (3-letter) + `ccode` (numeric) |
| `VDem_Core_Indices.csv` | V-Dem | `Code` = ISO3 |
| `UNDP_HDI_2023-24.csv` | UNDP HDI | text country names; multi-header Excel layout |
