import os, random, time
from datetime import datetime, timezone
from collections import deque
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from app.alerts import send_alert

API=os.getenv("MODEL_API_URL","http://localhost:8000")
THRESHOLD=float(os.getenv("ALERT_THRESHOLD",".7"))
REFRESH=int(os.getenv("REFRESH_SECONDS","3"))
st.set_page_config(page_title="Predictive Maintenance",page_icon="🏭",layout="wide")
st.title("🏭 Predictive Maintenance Dashboard")
st.caption("Simulated live equipment telemetry • Random Forest • 24-hour failure horizon")
for key, default in [("history",deque(maxlen=120)),("alerts",deque(maxlen=30)),
                     ("last_alert",0.0),("tick",0)]:
    if key not in st.session_state: st.session_state[key]=default
try:
    if not requests.get(API+"/health",timeout=3).json().get("model_loaded"):
        st.error("Model API is not ready."); st.stop()
except requests.RequestException:
    st.error("Cannot reach model API. Start the Docker services or API first."); st.stop()

st.sidebar.header("Controls")
st.sidebar.write(f"Refresh: {REFRESH}s | Alert threshold: {THRESHOLD:.0%}")
if st.sidebar.button("Reset stream"):
    st.session_state.history.clear(); st.session_state.alerts.clear()
    st.session_state.tick=0; st.session_state.last_alert=0; st.rerun()

t=st.session_state.tick; drift=min(t*.015,8)
reading={"temperature_c":round(random.gauss(68+drift,5),2),
 "vibration_mm_s":round(max(.1,random.gauss(4.1+drift*.12,.9)),2),
 "pressure_bar":round(random.gauss(7-drift*.025,.45),2),
 "current_a":round(random.gauss(32+drift*.45,3),2),
 "rpm":round(random.gauss(1500-drift*4,65),2)}
if random.random()<.08: reading[random.choice(list(reading))]=None
st.session_state.tick+=1
try: prediction=requests.post(API+"/predict",json=reading,timeout=5).json()
except requests.RequestException as exc: st.error(f"Prediction failed: {exc}"); st.stop()
prob=float(prediction["failure_probability"]); now=datetime.now(timezone.utc)
st.session_state.history.append({"timestamp":now,**reading,"failure_probability":prob})
if prob>=THRESHOLD and time.time()-st.session_state.last_alert>300:
    msg=f"High risk: {prob:.1%} predicted failure probability in 24h. Sensors: {reading}"
    st.session_state.alerts.append({"time":now.strftime("%Y-%m-%d %H:%M:%S UTC"),
                                    "probability":prob,"result":send_alert(msg)})
    st.session_state.last_alert=time.time()

a,b,c=st.columns(3)
a.metric("Failure probability (24h)",f"{prob:.1%}")
b.metric("
