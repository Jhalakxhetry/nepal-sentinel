import duckdb
import yaml
from sentinel.contracts import check_row 

with open("contracts.yaml") as f:
    contract = yaml.safe_load(f)

con = duckdb.connect("sentinel.duckdb", read_only=True)
df = con.execute("SELECT * FROM readings").df()
con.close()

def is_spike(row):
    same = df[(df.city == row["city"]) & (df.time.dt.hour == row["time"].hour) & (df.time != row["time"])].pm2_5
    spread = max(1.4826 * (same - same.median()).abs().median(), 5)
    return abs(row["pm2_5"]- same.median()) / spread > 3.5

def caught(row):
    return bool(check_row(row, contract)) or is_spike(row)

faults = {
    "missing pm10": lambda r: {**r, "pm10": None},
    "negative pm2_5": lambda r: {**r, "pm2_5": -5},
    "unknown city": lambda r: {**r, "city": "Delhi"},
    "text in temperature": lambda r: {**r, "temperature": "hot"},
    "PM2.5 times 5": lambda r: {**r, "pm2_5": r["pm2_5"]*5},
    "Fahrenheit sent": lambda r: {**r, "temperature": r["temperature"] * 9 / 5 + 32},
}

rows = df.sample(20, random_state=1).to_dict("records")
for name, break_it in faults.items():
    print(name, sum(caught(break_it(r)) for r in rows), "/ 20")

print("Unchanged rows flagged:", sum(caught(r) for r in rows), "/20")


