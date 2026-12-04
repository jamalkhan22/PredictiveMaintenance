from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "historical_sensor_data.csv"

def main(rows=6000, seed=42):
    rng = np.random.default_rng(seed)
    temp = rng.normal(68, 12, rows).clip(35, 115)
    vibration = rng.normal(4.2, 1.8, rows).clip(0.2, 13)
    pressure = rng.normal(7, 1.1, rows).clip(2.5, 11)
    current = rng.normal(32, 7, rows).clip(10, 65)
    rpm = rng.normal(1500, 180, rows).clip(700, 2100)
    score = (0.055
