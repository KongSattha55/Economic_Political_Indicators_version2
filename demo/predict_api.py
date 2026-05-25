from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_ROOT / "models"

# On Vercel, /tmp is the only writable directory; use it as a fallback cache
_VERCEL_MODEL_CACHE = Path("/tmp/models")

app = Flask(__name__)

# Blob URL for the large model file (set MODEL_BLOB_URL env var on Vercel)
_MODEL_BLOB_URL = os.environ.get("MODEL_BLOB_URL", "")

_model_cache: dict = {}


def _model_dir() -> Path:
    """Return the directory containing model artifacts, downloading the large
    model from Blob storage if it is missing (Vercel serverless environment)."""
    local = MODEL_DIR / "rf_gdp_model.joblib"
    if local.exists():
        return MODEL_DIR

    # Vercel: model is not committed; download from Blob to /tmp
    _VERCEL_MODEL_CACHE.mkdir(parents=True, exist_ok=True)
    cached = _VERCEL_MODEL_CACHE / "rf_gdp_model.joblib"
    if not cached.exists():
        if not _MODEL_BLOB_URL:
            raise RuntimeError(
                "rf_gdp_model.joblib not found locally and MODEL_BLOB_URL is not set. "
                "Upload the model to Vercel Blob and set the MODEL_BLOB_URL env var."
            )
        urllib.request.urlretrieve(_MODEL_BLOB_URL, cached)
    return _VERCEL_MODEL_CACHE


def _load_models() -> None:
    if _model_cache:
        return
    mdir = _model_dir()
    _model_cache["model"] = joblib.load(mdir / "rf_gdp_model.joblib")
    # Small artifacts are always committed alongside the code
    _model_cache["feature_columns"] = joblib.load(MODEL_DIR / "feature_columns.joblib")
    _model_cache["feature_medians"] = joblib.load(MODEL_DIR / "feature_medians.joblib")
    _model_cache["continents"] = joblib.load(MODEL_DIR / "continents.joblib")
    _model_cache["importances"] = joblib.load(MODEL_DIR / "top_importances.joblib")
    _model_cache["metrics"] = joblib.load(MODEL_DIR / "metrics.joblib")


# Eagerly load when running locally (all files present); on Vercel, load on
# first request to avoid a cold-start crash if MODEL_BLOB_URL is not yet set.
if (MODEL_DIR / "rf_gdp_model.joblib").exists():
    _load_models()
    model = _model_cache["model"]
    feature_columns: list[str] = _model_cache["feature_columns"]
    feature_medians: dict[str, float] = _model_cache["feature_medians"]
    continents: list[str] = _model_cache["continents"]
    importances: pd.Series = _model_cache["importances"]
    metrics: dict = _model_cache["metrics"]

# Separate political features, economic features, and region dummies
POLITICAL_FEATURES = [
    "wgi_voice_accountability",
    "wgi_political_stability",
    "wgi_govt_effectiveness",
    "wgi_regulatory_quality",
    "wgi_rule_of_law",
    "wgi_control_of_corruption",
    "vdem_electoral_democracy",
    "vdem_liberal_democracy",
    "vdem_participatory_democracy",
    "polity_democ",
    "polity_autoc",
    "polity_score",
    "polity2_score",
    "polity_durable",
    "polity_exec_constraints",
    "polity_party_competition",
]
ECON_FEATURES = ["imf_inflation_pct", "imf_govt_debt_pct_gdp"]
REGION_DUMMIES = [c for c in feature_columns if c.startswith("region_")]

# Human-readable labels and tooltips for every feature
FEATURE_LABELS: dict[str, dict[str, str]] = {
    "wgi_voice_accountability": {
        "label": "Voice & Accountability",
        "tooltip": "Perceptions of civil liberties, free press, and political participation. Range: −2.5 (weak) to +2.5 (strong).",
        "source": "WGI",
    },
    "wgi_political_stability": {
        "label": "Political Stability",
        "tooltip": "Likelihood of political instability or violence. Range: −2.5 (unstable) to +2.5 (stable).",
        "source": "WGI",
    },
    "wgi_govt_effectiveness": {
        "label": "Government Effectiveness",
        "tooltip": "Quality of public services, civil service, and policy formulation. Range: −2.5 to +2.5.",
        "source": "WGI",
    },
    "wgi_regulatory_quality": {
        "label": "Regulatory Quality",
        "tooltip": "Ability to formulate sound policies for private sector development. Range: −2.5 to +2.5.",
        "source": "WGI",
    },
    "wgi_rule_of_law": {
        "label": "Rule of Law",
        "tooltip": "Confidence in rules of society — contract enforcement, property rights, courts. Range: −2.5 to +2.5.",
        "source": "WGI",
    },
    "wgi_control_of_corruption": {
        "label": "Control of Corruption",
        "tooltip": "Extent to which public power is exercised for private gain. Range: −2.5 to +2.5.",
        "source": "WGI",
    },
    "vdem_electoral_democracy": {
        "label": "Electoral Democracy (V-Dem)",
        "tooltip": "Free and fair elections, suffrage, freedom of association. Range: 0 (autocratic) to 1 (democratic).",
        "source": "V-Dem",
    },
    "vdem_liberal_democracy": {
        "label": "Liberal Democracy (V-Dem)",
        "tooltip": "Rule of law, civil liberties, judicial and legislative constraints on executive. Range: 0 to 1.",
        "source": "V-Dem",
    },
    "vdem_participatory_democracy": {
        "label": "Participatory Democracy (V-Dem)",
        "tooltip": "Citizen participation in civil society, direct democracy, local government. Range: 0 to 1.",
        "source": "V-Dem",
    },
    "polity_democ": {
        "label": "Polity Democracy Score",
        "tooltip": "Institutionalized democracy component (competitiveness, openness, constraints). Range: 0 to 10.",
        "source": "Polity5",
    },
    "polity_autoc": {
        "label": "Polity Autocracy Score",
        "tooltip": "Institutionalized autocracy component. Range: 0 to 10 (higher = more autocratic).",
        "source": "Polity5",
    },
    "polity_score": {
        "label": "Polity Combined Score",
        "tooltip": "Democracy minus autocracy. Range: −10 (hereditary monarchy) to +10 (consolidated democracy).",
        "source": "Polity5",
    },
    "polity2_score": {
        "label": "Polity2 Score",
        "tooltip": "Revised Polity score handling interregnum / transition periods. Range: −10 to +10.",
        "source": "Polity5",
    },
    "polity_durable": {
        "label": "Regime Durability",
        "tooltip": "Years since the last regime change (3+ point shift in Polity score). Higher = more stable.",
        "source": "Polity5",
    },
    "polity_exec_constraints": {
        "label": "Executive Constraints",
        "tooltip": "Institutional constraints on executive decision-making. Range: 1 (unlimited) to 7 (accountable).",
        "source": "Polity5",
    },
    "polity_party_competition": {
        "label": "Party Competition",
        "tooltip": "Extent of political competition. Range: 1 (suppressed) to 5 (competitive).",
        "source": "Polity5",
    },
    "imf_inflation_pct": {
        "label": "Inflation Rate (%)",
        "tooltip": "Average consumer price inflation. Typical range: −5% (deflation) to 50%+ (crisis).",
        "source": "IMF WEO",
    },
    "imf_govt_debt_pct_gdp": {
        "label": "Government Debt (% GDP)",
        "tooltip": "Gross general government debt as a percentage of GDP. Typical range: 10% to 200%.",
        "source": "IMF WEO",
    },
}

# Top-5 features for the quick-form view
TOP_FEATURES = [
    "polity_durable",
    "vdem_liberal_democracy",
    "wgi_govt_effectiveness",
    "imf_govt_debt_pct_gdp",
    "imf_inflation_pct",
]


def _build_input_row(user_values: dict[str, float | None]) -> pd.DataFrame:
    """Build a single-row DataFrame matching the model's expected feature order.

    Fills missing values with training-set medians.  Sets continent dummies
    from the user-selected continent (defaults to all-zero = no continent signal).
    """
    _load_models()
    fc = _model_cache["feature_columns"]
    fm = _model_cache["feature_medians"]
    row: dict[str, float] = {}

    for col in fc:
        if col in user_values and user_values[col] is not None:
            row[col] = float(user_values[col])
        elif col.startswith("region_"):
            row[col] = 0.0
        elif col in fm:
            row[col] = float(fm[col])
        else:
            row[col] = 0.0

    # Apply continent selection
    continent = user_values.get("continent", "")
    if continent:
        region_col = f"region_{continent}"
        if region_col in fc:
            row[region_col] = 1.0

    return pd.DataFrame([row], columns=fc)


# ── Routes ───────────────────────────────────────────────────────────────────


@app.after_request
def _cors(response):
    """Allow cross-origin requests from the static demo page."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/api/model-info")
def model_info():
    """Return feature metadata, top importances, and model metrics."""
    _load_models()
    top5 = (
        _model_cache["importances"].head(5)
        .reset_index()
        .rename(columns={"index": "feature", 0: "importance"})
    )
    top5["label"] = top5["feature"].map(
        lambda f: FEATURE_LABELS.get(f, {}).get("label", f)
    )
    return jsonify(
        {
            "feature_columns": _model_cache["feature_columns"],
            "political_features": POLITICAL_FEATURES,
            "econ_features": ECON_FEATURES,
            "continents": _model_cache["continents"],
            "top_features": TOP_FEATURES,
            "feature_medians": _model_cache["feature_medians"],
            "feature_labels": FEATURE_LABELS,
            "top_importances": top5.to_dict(orient="records"),
            "metrics": _model_cache["metrics"],
        }
    )


@app.route("/api/predict", methods=["POST", "OPTIONS"])
def predict():
    """Run a GDP prediction from user-supplied feature values."""
    if request.method == "OPTIONS":
        return jsonify({}), 200

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    try:
        row_df = _build_input_row(data)
    except Exception as exc:
        return jsonify({"error": f"Invalid input: {exc}"}), 400

    # Predict GDP (USD bn) 3 years ahead
    gdp_pred = round(float(_model_cache["model"].predict(row_df)[0]), 1)

    # Build a summary of what the user provided vs. what was defaulted
    provided = {}
    defaulted = {}
    fm = _model_cache["feature_medians"]
    fc = _model_cache["feature_columns"]
    for col in fc:
        if col in data and data[col] is not None:
            provided[col] = data[col]
        elif col in fm:
            defaulted[col] = row_df.loc[0, col]

    continent = data.get("continent", "")

    return jsonify(
        {
            "prediction_gdp_usd_bn": gdp_pred,
            "continent": continent,
            "provided_features": provided,
            "defaulted_features": defaulted,
            "model_r2": _model_cache["metrics"]["r2"],
            "model_mae": _model_cache["metrics"]["mae"],
        }
    )


# ── CLI entrypoint ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GDP Predictor API")
    parser.add_argument("--port", type=int, default=5050, help="Port to listen on (default: 5050)")
    parser.add_argument("--debug", action="store_true", help="Enable Flask debug mode")
    args = parser.parse_args()

    _load_models()
    print(f"✓ Loaded model (R²={_model_cache['metrics']['r2']:.4f}, MAE={_model_cache['metrics']['mae']:.1f} Bn USD)")
    print(f"✓ {len(_model_cache['feature_columns'])} features, {len(_model_cache['continents'])} continents")
    print(f"✓ Listening on http://localhost:{args.port}")
    app.run(host="0.0.0.0", port=args.port, debug=args.debug)
