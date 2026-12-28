import json
import duckdb
import pandas as pd
import requests
import yaml
from sentinel.contracts import check_row

cities = {"Kathmandu":(27.7017, 85.3206), "Pokhara":(28.2669, 83.9685), "Biratnagar":(26.4831, 87.2834), "Nepalgunj":(28.0500, 81.6167)}

def get(url, lat, lon, fields):
    r = requests.get(url, params={
        "latitude": lat, "longitude": lon, "hourly": fields, "past_days":7, "forecast_days": 1, "timezone": "Asia/Kathmandu"}, timeout=60)
    r.raise_for_status()
    return pd.DataFrame(r.json()["hourly"])

with open("contracts.yaml") as f:
    contract = yaml.safe_load(f)

con = duckdb.connect("sentinel.duckdb")
con.execute("""CREATE TABLE IF NOT EXISTS readings (city TEXT, time TIMESTAMP, temperature DOUBLE, rain DOUBLE, pm2_5 DOUBLE, pm10 DOUBLE, PRIMARY KEY (city, time))""")
con.execute("""CREATE TABLE IF NOT EXISTS quarantine (city TEXT, time TEXT, row TEXT, reasons TEXT, PRIMARY KEY (city, time))""")

now = pd.Timestamp.now(tz="Asia/Kathmandu").strftime("%Y-%m-%dT%H:%M")
good = bad = 0

for city, (lat, lon) in cities.items():
    weather = get("https://api.open-meteo.com/v1/forecast",
                  lat, lon, "temperature_2m,precipitation")
    air = get("https://air-quality-api.open-meteo.com/v1/air-quality",
              lat, lon, "pm2_5,pm10")
    df = weather.merge(air, on="time")
    df = df[df["time"] <= now].rename(columns={"temperature_2m":"temperature", "precipitation": "rain"})
    for row in df.to_dict("records"):
        row["city"] = city 
        errors = check_row(row, contract)
        if errors:
            con.execute("INSERT OR REPLACE INTO QUARANTINE VALUES (?,?,?,?)", [city, row["time"], json.dumps(row), "; " .join(errors)])
            bad += 1
        else:
            con.execute("INSERT OR REPLACE INTO READINGS VALUES (?,?,?,?,?,?)", [row[c] for c in contract])
            good += 1
print("Good:", good, "Quarantined:", bad)
con.close()

