import os, smtplib, requests
from email.message import EmailMessage

def send_alert(message):
    webhook = os.getenv("ALERT_WEBHOOK_URL","").strip()
    if webhook:
        try:
            r=requests.post(webhook,json={"text":message},timeout=8); r.raise_for_status()
            return "Webhook alert sent."
        except requests.RequestException as exc:
            return f"Webhook failed: {exc}"
    host=os.getenv("SMTP_HOST","").strip()
    if host:
        try:
            msg=EmailMessage(); msg["Subject"]="Predictive Maintenance: High Failure Risk"
            msg["From"]=os.getenv("SMTP_FROM",os.getenv("SMTP_USER","alerts@example.com"))
            msg["To"]=os.getenv("ALERT_TO",""); msg.set_content(message)
            with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=10) as server:
                server.starttls()
                if os.getenv("SMTP_USER"): server.login(os.getenv("SMTP_USER"),os.getenv("SMTP_PASSWORD",""))
                server.send_message(msg)
            return "Email alert sent."
        except Exception as exc:
            return f"Email failed: {exc}"
    return "No external alert channel configured; alert recorded in dashboard."
