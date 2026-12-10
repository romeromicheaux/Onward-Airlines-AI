
import csv
import random
from pathlib import Path

random.seed(42)

output = Path(__file__).resolve().parent / "passenger_training_data.csv"

fields = [
    "group_size",
    "extra_cost",
    "arrival_delay_hours",
    "same_airline",
    "seats_together",
    "price_sensitive",
    "accepted",
]

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    for _ in range(1000):
        group_size = random.randint(1, 6)
        extra_cost = random.choice([0, 25, 50, 100, 150, 200])
        arrival_delay = random.choice([0, 1, 2, 3, 4, 6])
        same_airline = random.randint(0, 1)
        seats_together = random.randint(0, 1)
        price_sensitive = random.randint(0, 1)

        score = (
            2.0
            - (extra_cost / 100) * (1.5 if price_sensitive else 0.6)
            - arrival_delay * 0.45
            + same_airline * 0.5
            + seats_together * (0.9 if group_size > 1 else 0.1)
            + random.gauss(0, 0.7)
        )

        accepted = int(score > 0)

        writer.writerow({
            "group_size": group_size,
            "extra_cost": extra_cost,
            "arrival_delay_hours": arrival_delay,
            "same_airline": same_airline,
            "seats_together": seats_together,
            "price_sensitive": price_sensitive,
            "accepted": accepted,
        })

print(f"Created 1000 fictional passenger records: {output}")
