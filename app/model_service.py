from pathlib import Path
import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).resolve().parents[1]/"models"/"failure_model.joblib"
FEATURES = ["temperature_c","vibration_mm_s","pressure_bar","current_a","rpm"]
app = FastAPI(title="Predictive Maintenance Model API", version="1.0")
model = None

class Reading(BaseModel):
    temperature_c: float|None = Field(None, ge=-20, le=200)
    vibration_mm_s: float|None = Field(None, ge=0, le=50)
    pressure_bar: float|None = Field(None, ge=0, le=50)
    current_a: float|None = Field(None, ge=0, le=200)
    rpm: float|None = Field(None, ge=0, le=10000)

@app.on_event("startup")
def load_model():
    global model
    if not MODEL_PATH.exists():
        raise RuntimeError("Model missing. Run scripts/train_model.py first.")
    model = joblib.load(MODEL_PATH)

@app.get("/health")
def health():
    return {"status":"ok","model_loaded":model is not None}

@app.post("/predict")
def predict(reading: Reading):
    if model is None:
        raise HTTPException(503,"Model not loaded")
    row = [[reading.model_dump().get(k) for k in FEATURES]]
    probability = float(model.predict_proba(row)[0][1])
    return {"failure_probability":round(probability,4),
            "predicted_failure_within_24h":bool(probability>=.5),
            "alert_threshold":.7,"alert":bool(probability>=.7),
            "prediction_window":"next 24 hours"}
