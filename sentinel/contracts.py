import math
from datetime import datetime

def check_row(row, contract):
    errors = []
    for column, rule in contract.items():
        value = row.get(column)
        if value is None or (isinstance(value, float) and math.isnan(value)):
            errors.append(f"{column} is missing")
            continue
        if rule["type"] == "number":
            if not isinstance(value, (int, float)):
                errors.append(f"{column} is not a number")
            elif "min" in rule and value < rule["min"]:
                errors.append(f"{column} is below {rule['min']}")
            elif "max" in rule and value > rule["max"]:
                errors.append(f"{column} is above {rule['max']}")
        elif rule["type"] == "time":
            try:
                datetime.fromisoformat(str(value))
            except ValueError:
                errors.append(f"{column} is not a valid time")
        if "allowed" in rule and value not in rule["allowed"]:
            errors.append(f"{column} is not allowed")
    return errors