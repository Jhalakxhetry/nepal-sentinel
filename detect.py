import duckdb
import pandas as pd

con = duckdb.connect("sentinel.duckdb")
df = con.execute("SELECT city, time, pm2_5 FROM readings").df()
found = []

for  (city, hour), group in df.groupby([df["city"], df["time"].dt.hour]):
    if len(group) < 5:
        continue
    for i, row in group.iterrows():
        others = group["pm2_5"].drop(i)
        usual = others.median()
        spread = max(1.4826 * (others - usual).abs().median(), 5)
        score = (row["pm2_5"] - usual) / spread
        if abs(score) > 3.5:
            found.append([city, row["time"], row["pm2_5"], usual, round(score, 1)])

result = pd.DataFrame(found, columns=["city", "time", "pm2_5", "usual", "score"])
con.execute("CREATE OR REPLACE TABLE anomalies AS SELECT * FROM result")
con.close()

print("Anomalies:", len(result))
print(result.head(10).to_string(index=False))
