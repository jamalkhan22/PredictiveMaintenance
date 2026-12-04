# Assignment Report: Build a Predictive Maintenance Dashboard with Real-Time Alerts

**Course:** Business Intelligence and Data Analytics  
**Student:** ____________________  **Roll No.:** ____________________  
**College:** Viva College

## 1. Objective
Build an end-to-end predictive maintenance prototype that ingests simulated industrial sensor data, predicts failure within 24 hours, displays insights in a dashboard, and triggers alerts when risk exceeds a threshold.

## 2. Tools
Python, Pandas, NumPy, Scikit-learn Random Forest, FastAPI, Streamlit, Plotly, Docker and Docker Compose.

## 3. Sensor metrics
Temperature (°C), vibration (mm/s), pressure (bar), electrical current (A), and motor speed (RPM).

## 4. Data ingestion and preparation
A simulated generator supplies readings at regular intervals. A synthetic historical labeled dataset is used for training. Missing values are handled by median imputation. The dashboard checks recent averages against its initial baseline to flag possible sensor drift.

## 5. Machine learning
A Random Forest binary classifier estimates whether failure will occur within the next 24 hours. The target is `failure_within_24h`. The fitted preprocessing and classifier pipeline is saved for model serving.

## 6. Dashboard and alerts
The Streamlit dashboard displays sensor values, predicted failure probability, a risk decision, trend charts, drift status and alert history. A webhook or SMTP email can be triggered when probability is at least 0.70. A cooldown prevents repeated alerts. Without external credentials, alerts are recorded in the dashboard.

## 7. Deployment
The model API and dashboard are containerized separately and started using Docker Compose. Deployment, API and shutdown instructions are in README.md.

## 8. Conclusion
The prototype demonstrates simulated streaming, five sensor metrics, binary failure prediction, a real-time dashboard, threshold-based alerts and Docker deployment. Synthetic data is for demonstration only and must not be treated as a validated industrial model.

## 9. Evidence to add after running
Add genuine screenshots of the dashboard, `/docs`, `/health`, Docker containers and model training metrics. Do not claim deployment or testing until actually performed.
