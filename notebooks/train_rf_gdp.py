"""Train Random Forest to forecast GDP 3 years ahead and persist artifacts.

Saves to ../models/:
  - rf_gdp_model.joblib         trained sklearn pipeline
  - feature_columns.joblib      ordered list of columns the model expects
  - feature_medians.joblib      training-set medians for default values
  - continents.joblib           list of continents present in training
  - top_importances.joblib      DataFrame of feature importances (sorted)
  - metrics.joblib              dict with R2, MAE, n_train, n_test
"""
from pathlib import Path

import joblib
import pandas as pd
import country_converter as coco
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "processed" / "Master_EconDev_PoliticalIndicators_cleaned.csv"
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(exist_ok=True)

df = pd.read_csv(CSV_PATH)
df = df.sort_values(["country_code", "year"]).reset_index(drop=True)

# 1 & 2: target = imf_gdp_usd_bn shifted -3 years per country
df["target_gdp_usd_bn"] = df.groupby("country_code")["imf_gdp_usd_bn"].shift(-3)

# 4: ISO3 → continent, drop unresolved (IMF aggregates leak GDP signal)
unique_codes = df["country_code"].dropna().unique().tolist()
cc = coco.CountryConverter()
continents = cc.convert(names=unique_codes, src="ISO3", to="continent", not_found="UNKNOWN")
code_to_continent = dict(zip(unique_codes, continents))
df["continent"] = df["country_code"].map(code_to_continent)
df = df[df["continent"] != "UNKNOWN"].reset_index(drop=True)
region_dummies = pd.get_dummies(df["continent"], prefix="region")

# 3: features = political + economic baseline + region dummies
political_features = [
    "wgi_voice_accountability", "wgi_political_stability", "wgi_govt_effectiveness",
    "wgi_regulatory_quality", "wgi_rule_of_law", "wgi_control_of_corruption",
    "vdem_electoral_democracy", "vdem_liberal_democracy", "vdem_participatory_democracy",
    "polity_democ", "polity_autoc", "polity_score", "polity2_score",
    "polity_durable", "polity_exec_constraints", "polity_party_competition",
]
econ_baseline = ["imf_inflation_pct", "imf_govt_debt_pct_gdp"]
feature_cols = political_features + econ_baseline

X = pd.concat([df[feature_cols], region_dummies], axis=1)
y = df["target_gdp_usd_bn"]

mask = y.notna() & X.notna().all(axis=1)
X = X.loc[mask].reset_index(drop=True)
y = y.loc[mask].reset_index(drop=True)

print(f"Final dataset shape: X={X.shape}, y={y.shape}")

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
r2 = r2_score(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)
print(f"R2 score on test set: {r2:.4f}")

importances = (
    pd.Series(model.feature_importances_, index=X.columns)
    .sort_values(ascending=False)
)
print("\nTop 5 most important features:")
for name, imp in importances.head(5).items():
    print(f"  {name}: {imp:.4f}")

# Persist artifacts for the Streamlit app
feature_medians = X_train.median(numeric_only=True).to_dict()
continents_sorted = sorted(df["continent"].unique().tolist())

joblib.dump(model, MODEL_DIR / "rf_gdp_model.joblib")
joblib.dump(list(X.columns), MODEL_DIR / "feature_columns.joblib")
joblib.dump(feature_medians, MODEL_DIR / "feature_medians.joblib")
joblib.dump(continents_sorted, MODEL_DIR / "continents.joblib")
joblib.dump(importances, MODEL_DIR / "top_importances.joblib")
joblib.dump(
    {"r2": float(r2), "mae": float(mae), "n_train": len(X_train), "n_test": len(X_test)},
    MODEL_DIR / "metrics.joblib",
)
print(f"\nSaved artifacts to {MODEL_DIR}")
