import yaml
from sentinel.contracts import check_row

with open("contracts.yaml") as f:
    contract = yaml.safe_load(f)

good = {"city": "Pokhara", "time": "2026-12-28T10:00", "temperature": 16.5, "rain": 0.0, "pm2_5": 21.7, "pm10": 23.3}

def test_good_row_passes():
    assert check_row(good, contract) == []

def test_negative_rain_fails():
    assert check_row({**good,"rain": -1.0}, contract)

def test_unknown_rain_fails():
    assert check_row({**good,"city": "Delhi"}, contract)

def test_missing_rain_fails():
    assert check_row({**good,"pm10": float("nan")}, contract)

def test_text_temperature_fails():
    assert check_row({**good,"temperature": "hot"}, contract)