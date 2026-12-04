from pathlib import Path
import json, joblib, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "historical_sensor_data.csv"
MODEL_DIR = ROOT / "models"
FEATURES = ["temperature_c","vibration_mm_s","pressure_bar","current_a","rpm"]

def main():
    if not DATA.exists():
        from generate_historical import main as generate
        generate()
    df = pd.read_csv(DATA)
    X, y = df[FEATURES], df["failure_within_24h"].astype(int)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(n_estimators=180, max_depth=12,
          min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=-1))
    ])
    model.fit(Xtr, ytr)
    p = model.predict_proba(Xte)[:,1]
    metrics = {"accuracy": float(accuracy_score(yte, p>=.5)),
               "roc_auc": float(roc_auc_score(yte,p)),
               "classification_report": classification_report(yte,p>=.5,output_dict=True),
               "training_rows":len(Xtr),"test_rows":len(Xte),
               "features":FEATURES,"target":"failure_within_24h",
               "note":"Synthetic educational data; not industrial validation."}
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_DIR/"failure_model.joblib")
    (MODEL_DIR/"training_metrics.json").write_text(json.dumps(metrics,indent=2))
    print({k:v for k,v in metrics.items() if k!="classification_report"})

if __name__ == "__main__":
    main()
