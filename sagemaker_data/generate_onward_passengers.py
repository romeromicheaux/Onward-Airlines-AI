"""
ONWARD AIRLINES - synthetic passenger rebooking dataset generator.

All passengers, airlines, and flights are FICTIONAL. The acceptance label is
generated from rules written in this script, so a model trained on it learns
these rules back. It demonstrates the pipeline; it is not real airline data.

Pricing follows the Onward Airlines rules:
  - Base change fare: $300 per person
  - Last-minute premium: +$500 per person for the earliest replacement flight
  - Group discount on early flights when seats allow:
      6-7 travelers  -> $100 off per ticket
      8-10 travelers -> $150 off per ticket
      11+ travelers  -> $200 off per ticket
"""
import sys
import numpy as np
import pandas as pd

SEED = 42
N_ROWS = 5000
out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
rng = np.random.default_rng(SEED)

ALT_AIRLINES = ["Onward", "SkyBridge", "Lone Star Air", "Horizon Pacific"]
TRIP_PURPOSES = ["business", "leisure", "family", "emergency"]
LOYALTY = ["none", "silver", "gold", "platinum"]


def group_discount(size):
    if size >= 11:
        return 200
    if size >= 8:
        return 150
    if size >= 6:
        return 100
    return 0


rows = []
for i in range(N_ROWS):
    trip_purpose = rng.choice(TRIP_PURPOSES, p=[0.30, 0.40, 0.22, 0.08])
    loyalty_tier = rng.choice(LOYALTY, p=[0.50, 0.25, 0.17, 0.08])

    # Group size: mostly solo or small; some larger parties
    group_size = int(rng.choice(
        [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15],
        p=[0.38, 0.20, 0.10, 0.09, 0.05, 0.05, 0.04, 0.03, 0.03, 0.02, 0.01]))

    price_sensitivity = int(rng.integers(1, 6))          # 1 = low, 5 = high
    preferred_airline = rng.choice(ALT_AIRLINES, p=[0.45, 0.25, 0.18, 0.12])
    offered_airline = rng.choice(ALT_AIRLINES, p=[0.40, 0.25, 0.20, 0.15])
    airline_match = int(preferred_airline == offered_airline)

    is_earliest_flight = int(rng.random() < 0.40)
    hours_until_departure = round(float(rng.uniform(0.5, 6) if is_earliest_flight
                                        else rng.uniform(3, 30)), 1)
    arrival_delay_hours = round(float(rng.uniform(0.5, 3) if is_earliest_flight
                                      else rng.uniform(2, 20)), 1)
    connections = int(rng.choice([0, 1, 2], p=[0.55, 0.35, 0.10]))
    seats_available = int(rng.integers(0, 40))
    group_seated_together = int(seats_available >= group_size and rng.random() < 0.85)

    # Rules-based pricing (per person)
    cost = 300 + (500 if is_earliest_flight else 0)
    discount = 0
    if is_earliest_flight and seats_available >= group_size:
        discount = group_discount(group_size)
    cost_per_person = cost - discount

    travel_credit_offered = int(rng.random() < 0.30)
    credit_amount = int(rng.choice([50, 100, 150])) if travel_credit_offered else 0

    # ---- Hidden acceptance logic (what the model should learn) ----
    score = 1.2
    score -= 0.18 * arrival_delay_hours
    score -= 0.0022 * cost_per_person * (price_sensitivity / 3)
    score += 0.9 * airline_match
    score -= 0.55 * connections
    score += 0.008 * credit_amount
    score += 0.6 * (discount > 0)
    if group_size > 1:
        score += 1.0 * group_seated_together - 0.8 * (1 - group_seated_together)
    if trip_purpose in ("business", "emergency"):
        score += 1.1 * is_earliest_flight      # urgent travelers want speed
        score += 0.0012 * cost_per_person      # and care less about price
    if trip_purpose == "family":
        score += 0.7 * group_seated_together
    score += {"none": 0, "silver": 0.2, "gold": 0.4, "platinum": 0.6}[loyalty_tier] * airline_match
    score += rng.normal(0, 0.8)                # real people are unpredictable

    accepted = int(rng.random() < 1 / (1 + np.exp(-score)))

    rows.append({
        "passenger_id": f"PAX{i+1:05d}",
        "accepted": accepted,
        "trip_purpose": trip_purpose,
        "loyalty_tier": loyalty_tier,
        "group_size": group_size,
        "price_sensitivity": price_sensitivity,
        "preferred_airline": preferred_airline,
        "offered_airline": offered_airline,
        "airline_match": airline_match,
        "is_earliest_flight": is_earliest_flight,
        "hours_until_departure": hours_until_departure,
        "arrival_delay_hours": arrival_delay_hours,
        "connections": connections,
        "seats_available": seats_available,
        "group_seated_together": group_seated_together,
        "group_discount_per_ticket": discount,
        "cost_per_person": cost_per_person,
        "total_group_cost": cost_per_person * group_size,
        "travel_credit_offered": travel_credit_offered,
        "credit_amount": credit_amount,
    })

df = pd.DataFrame(rows)
df.to_csv(f"{out_dir}/onward_passengers_full.csv", index=False)

# ---- SageMaker built-in XGBoost format ----
# label first, numbers only, no header, no ID column
model_df = df.drop(columns=["passenger_id", "preferred_airline", "offered_airline"])
model_df = pd.get_dummies(model_df, columns=["trip_purpose", "loyalty_tier"], dtype=int)
cols = ["accepted"] + [c for c in model_df.columns if c != "accepted"]
model_df = model_df[cols]

shuffled = model_df.sample(frac=1, random_state=SEED).reset_index(drop=True)
n_train = int(len(shuffled) * 0.70)
n_val = int(len(shuffled) * 0.15)
train = shuffled.iloc[:n_train]
val = shuffled.iloc[n_train:n_train + n_val]
test = shuffled.iloc[n_train + n_val:]

train.to_csv(f"{out_dir}/train.csv", index=False, header=False)
val.to_csv(f"{out_dir}/validation.csv", index=False, header=False)
test.to_csv(f"{out_dir}/test.csv", index=False, header=False)
pd.Series(cols).to_csv(f"{out_dir}/feature_columns.txt", index=False, header=False)

print(f"rows={len(df)} accept_rate={df.accepted.mean():.2%}")
print(f"train={len(train)} validation={len(val)} test={len(test)} features={len(cols)-1}")
print(df.groupby("trip_purpose").accepted.mean().round(3).to_string())
print(df.groupby("is_earliest_flight").accepted.mean().round(3).to_string())
