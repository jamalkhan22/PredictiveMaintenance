import json, random, time
from datetime import datetime, timezone

while True:
    print(json.dumps({"timestamp":datetime.now(timezone.utc).isoformat(),
      "temperature_c":round(random.gauss(68,7),2),
      "vibration_mm_s":round(max(.1,random.gauss(4.2,1.2)),2),
      "pressure_bar":round(random.gauss(7,.7),2),
      "current_a":round(random.gauss(32,5),2),
      "rpm":round(random.gauss(1500,100),2)}),flush=True)
    time.sleep(2)
