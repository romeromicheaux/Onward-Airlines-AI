
import csv
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "passenger_training_data.csv"
MODEL_FILE = BASE_DIR / "passenger_preference_model.joblib"

FEATURES = [
    "group_size",
    "extra_cost",
    "arrival_delay_hours",
    "same_airline",
    "seats_together",
    "price_sensitive",
]

X = []
y = []

# Load our fictional passenger records
with DATA_FILE.open("r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        X.append([float(row[feature]) for feature in FEATURES])
        y.append(int(row["accepted"]))

# Reserve 20% of records for testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

# Train the machine-learning model
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=8,
    random_state=42,
)

model.fit(X_train, y_train)

# Evaluate predictions on unseen records
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print("\nONWARD AIRLINES - PASSENGER PREFERENCE MODEL")
print("-" * 48)
print(f"Training records: {len(X_train)}")
print(f"Testing records:  {len(X_test)}")
print(f"Model accuracy:   {accuracy:.2%}")

print("\nClassification report:")
print(classification_report(y_test, predictions, zero_division=0))

# Save the trained model and feature order
joblib.dump(
    {"model": model, "features": FEATURES},
    MODEL_FILE,
)

print(f"\nModel saved: {MODEL_FILE.name}")
