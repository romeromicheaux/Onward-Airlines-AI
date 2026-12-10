# ONWARD AIRLINES — Synthetic Passenger Rebooking Dataset

5,000 fictional passengers who were offered a replacement flight after a disruption. The label `accepted` says whether they took it (1) or not (0). About 48% accepted, so the classes are balanced.

**All of this data is synthetic.** The passengers, airlines (Onward, SkyBridge, Lone Star Air, Horizon Pacific) and flights are made up. The acceptance pattern comes from rules in `generate_onward_passengers.py`, so a model trained on it learns those rules back. That's fine for a demo. Say so on your README and in interviews.

## Files

| File | What it is |
| --- | --- |
| `onward_passengers_full.csv` | All 5,000 rows with headers and readable text values. Use it to explore the data. |
| `train.csv` | 3,500 rows (70%) for SageMaker training |
| `validation.csv` | 750 rows (15%) SageMaker checks against while training |
| `test.csv` | 750 rows (15%) held back to test the finished model |
| `test_features.csv` | Same 750 test rows with the label removed, ready for Batch Transform |
| `feature_columns.txt` | Column names, in order, for the three files above |
| `generate_onward_passengers.py` | The script that made all of it. Change the rules and rerun it. |

`train.csv`, `validation.csv` and `test.csv` are already in the format SageMaker's built-in XGBoost wants: **label in the first column, numbers only, no header row.**

## Columns

| Column | Meaning |
| --- | --- |
| `accepted` | **Label.** 1 = took the replacement flight, 0 = didn't |
| `trip_purpose` | business, leisure, family, emergency |
| `loyalty_tier` | none, silver, gold, platinum |
| `group_size` | Travelers in the party (1–15) |
| `price_sensitivity` | 1 (doesn't care) to 5 (very price-sensitive) |
| `preferred_airline` / `offered_airline` | Airline the passenger likes vs. the one offered |
| `airline_match` | 1 if offered airline = preferred airline |
| `is_earliest_flight` | 1 if this is the earliest replacement flight |
| `hours_until_departure` | Hours until the replacement flight leaves |
| `arrival_delay_hours` | How much later they arrive than originally planned |
| `connections` | 0, 1 or 2 stops |
| `seats_available` | Open seats on the replacement flight |
| `group_seated_together` | 1 if the whole party gets seats on it |
| `group_discount_per_ticket` | $0, $100, $150 or $200 |
| `cost_per_person` | Change cost after discount |
| `total_group_cost` | `cost_per_person` × `group_size` |
| `travel_credit_offered` / `credit_amount` | Whether a credit was offered, and how much ($50–$150) |

In the training files, `trip_purpose` and `loyalty_tier` are split into 0/1 columns (one-hot encoding), and the airline names and passenger ID are dropped.

## Pricing rules used (same as the app)

- Base change fare: **$300** per person
- Earliest flight: **+$500** per person (last-minute premium)
- Group discount on the earliest flight, only if seats fit the whole party: **6–7 travelers $100 off, 8–10 $150 off, 11+ $200 off** per ticket

## Patterns built into the label

- Long arrival delays and extra connections lower acceptance.
- Higher cost lowers acceptance, more so for price-sensitive passengers.
- Business and emergency travelers favor the earliest flight and care less about price.
- Groups accept more when they can sit together; families especially.
- Getting their preferred airline helps, more so for loyalty members.
- Discounts and travel credits raise acceptance.
- Random noise is added, so nobody's behavior is perfectly predictable.

## What to expect

A quick test model scored **AUC about 0.78 and about 71% accuracy** on `test.csv`. XGBoost in SageMaker should land in the same neighborhood. A score near 100% would mean something's wrong.

## Running it in SageMaker (short version)

1. Upload `train.csv` and `validation.csv` to S3, for example `s3://<your-bucket>/onward/train/` and `s3://<your-bucket>/onward/validation/`.
2. Create a training job with the built-in **XGBoost** algorithm, content type `text/csv`.
3. Hyperparameters to start: `objective=binary:logistic`, `eval_metric=auc`, `num_round=200`, `max_depth=4`, `eta=0.1`.
4. Train on a small instance such as `ml.m5.large`. It should take a few minutes.
5. Get predictions with **Batch Transform** on `test_features.csv`, then compare its predictions with the labels in `test.csv`, or **Serverless Inference**. Delete any endpoint when you're done.
6. Each prediction is a probability from 0 to 1. That's the "predicted acceptance" number your Streamlit app can show.
