import requests

BASE = "http://localhost:8000"

def test_health():
    r = requests.get(BASE + "/health", timeout=5)
    assert r.status_code == 200
    assert r.json()["model_loaded"] is True

def test_prediction():
    r = requests.post(
        BASE + "/predict",
        json={
            "temperature_c": 95,
            "vibration_mm_s": 9.5,
            "pressure_bar": 5.2,
            "current_a": 48,
            "rpm": 1250
        },
        timeout=5
    )
    assert r.status_code == 200
    assert 0 <= r.json()["failure_probability"] <= 1
