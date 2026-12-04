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
    if key not in st.session_state:
        st.session_state[key]=default

try:
    if not requests.get(API+"/health",timeout=3).json().get("model_loaded"):
        st.error("Model API is not ready.")
        st.stop()
except requests.RequestException:
    st.error("Cannot reach model API. Start the Docker services or API first.")
    st.stop()

st.sidebar.header("Controls")
st.sidebar.write(f"Refresh: {REFRESH}s | Alert threshold: {THRESHOLD:.0%}")

if st.sidebar.button("Reset stream"):
    st.session_state.history.clear()
    st.session_state.alerts.clear()
    st.session_state.tick=0
    st.session_state.last_alert=0
    st.rerun()

t=st.session_state.tick
drift=min(t*.015,8)

reading={
    "temperature_c":round(random.gauss(68+drift,5),2),
    "vibration_mm_s":round(max(.1,random.gauss(4.1+drift*.12,.9)),2),
    "pressure_bar":round(random.gauss(7-drift*.025,.45),2),
    "current_a":round(random.gauss(32+drift*.45,3),2),
    "rpm":round(random.gauss(1500-drift*4,65),2)
}

if random.random()<.08:
    reading[random.choice(list(reading))]=None

st.session_state.tick+=1

try:
    prediction=requests.post(API+"/predict",json=reading,timeout=5).json()
except requests.RequestException as exc:
    st.error(f"Prediction failed: {exc}")
    st.stop()

prob=float(prediction["failure_probability"])
now=datetime.now(timezone.utc)

st.session_state.history.append({"timestamp":now,**reading,"failure_probability":prob})

if prob>=THRESHOLD and time.time()-st.session_state.last_alert>300:
    msg=f"High risk: {prob:.1%} predicted failure probability in 24h. Sensors: {reading}"
    st.session_state.alerts.append({
        "time":now.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "probability":prob,
        "result":send_alert(msg)
    })
    st.session_state.last_alert=time.time()

a,b,c=st.columns(3)
a.metric("Failure probability (24h)",f"{prob:.1%}")
b.metric("Model decision","HIGH RISK" if prob>=.5 else "Normal")
c.metric("Alert","🚨 Triggered" if prob>=THRESHOLD else "No alert")

if prob>=THRESHOLD:
    st.error(f"Threshold exceeded: {prob:.1%} ≥ {THRESHOLD:.0%}")
else:
    st.success(f"Below alert threshold ({THRESHOLD:.0%})")

st.subheader("Live sensor values")
cols=st.columns(5)

for col,(key,label,unit) in zip(cols,[
    ("temperature_c","Temperature","°C"),
    ("vibration_mm_s","Vibration","mm/s"),
    ("pressure_bar","Pressure","bar"),
    ("current_a","Current","A"),
    ("rpm","Motor speed","RPM")
]):
    col.metric(label,"Missing" if reading[key] is None else f"{reading[key]} {unit}")

hist=pd.DataFrame(list(st.session_state.history))

if len(hist)>=12:
    recent=hist.tail(12)
    baseline=hist.head(min(12,len(hist)))
    drifted=[]

    for key in ["temperature_c","vibration_mm_s","pressure_bar","current_a","rpm"]:
        x,y=recent[key].mean(),baseline[key].mean()
        if pd.notna(x) and pd.notna(y) and abs(x-y)>max(abs(y)*.25,1):
            drifted.append(key)

    if drifted:
        st.warning("Possible sensor drift: "+", ".join(drifted))
    else:
        st.success("No major sensor drift detected")
else:
    st.info("Collecting baseline readings for drift monitoring.")

if not hist.empty:
    st.subheader("Sensor and failure-risk trends")
    long=hist.melt(
        id_vars=["timestamp"],
        value_vars=["temperature_c","vibration_mm_s","pressure_bar","current_a","rpm"],
        var_name="sensor",
        value_name="reading"
    )
    st.plotly_chart(px.line(long,x="timestamp",y="reading",color="sensor"),use_container_width=True)
    st.plotly_chart(px.line(
        hist,
        x="timestamp",
        y="failure_probability",
        title="Predicted failure probability (next 24 hours)"
    ),use_container_width=True)

st.subheader("Alert history")
st.dataframe(pd.DataFrame(list(st.session_state.alerts)),use_container_width=True)
st.caption("Educational synthetic-data demo. Validate on real equipment data before operational use.")

time.sleep(max(1,REFRESH))
st.rerun()
