import yaml
from sentinel.contracts import check_row

with open("contracts.yaml") as f:
    contract = yaml.safe_load(f)

row = {"city": "Delhi", "time": "2026-12-28T10:00", "temperature": 80, "rain": 0, "pm2_5": -5}
print(check_row(row, contract))
