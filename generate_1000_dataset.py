import random
import csv

random.seed(123)

header = ["Age", "Weight_kg", "Activity_Level", "Temperature_C", "Daily_Water_Litres"]
activity_levels = ["Low", "Medium", "High"]

rows = []

for i in range(1000):
    age = random.randint(18, 60)
    weight = random.randint(50, 95)
    activity = random.choice(activity_levels)
    temperature = random.randint(24, 40)

    # Base water formula
    water = weight * 0.033

    # Activity adjustment
    if activity == "Medium":
        water += random.uniform(0.3, 0.7)
    elif activity == "High":
        water += random.uniform(0.8, 1.2)

    # Temperature adjustment
    if temperature > 35:
        water += random.uniform(0.7, 1.2)
    elif temperature > 30:
        water += random.uniform(0.3, 0.6)

    # Add realistic noise
    water += random.uniform(-0.4, 0.4)

    water = round(water, 2)

    rows.append([age, weight, activity, temperature, water])

with open("hydration_dataset_1000.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print("✅ 1000 unique hydration records generated successfully!")