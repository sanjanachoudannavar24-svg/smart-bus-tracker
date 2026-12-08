import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# some stops are busier than others (stop_id: weight)
stop_weight = {1: 0.9, 2: 1.0, 3: 1.3, 4: 1.1, 5: 1.2}

rows = []
for day in range(7):            # 0 = Monday ... 6 = Sunday
    for hour in range(6, 22):   # 6 AM to 9 PM
        for stop in range(1, 6):
            for _ in range(5):  # 5 samples for each combination
                base = 10
                if 8 <= hour <= 10:
                    base = 40   # morning rush
                elif 17 <= hour <= 19:
                    base = 45   # evening rush
                elif 12 <= hour <= 14:
                    base = 22   # lunch time
                if day >= 5:
                    base *= 0.6  # weekends are quieter
                base *= stop_weight[stop]

                passengers = int(max(0, rng.normal(base, base * 0.2)))

                if passengers < 15:
                    level = "Low"
                elif passengers < 35:
                    level = "Medium"
                else:
                    level = "High"

                rows.append([hour, day, stop, passengers, level])

df = pd.DataFrame(
    rows, columns=["hour", "day_of_week", "stop_id", "passengers", "crowd_level"]
)
df.to_csv("crowd_data.csv", index=False)

print("Rows created:", len(df))
print(df["crowd_level"].value_counts())