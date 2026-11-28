
import os
import joblib
import pandas as pd

from collections import defaultdict, deque

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

# Configuration
DATA_PATH = "data/driver_ride_history.csv"
MODEL_PATH = "models/ride_acceptance_model_v2.joblib"


# 1. Load dataset
df = pd.read_csv(DATA_PATH)

df["request_datetime"] = pd.to_datetime(
    df["request_datetime"]
)

df = df.sort_values(
    "request_datetime"
).reset_index(drop=True)

print("Dataset preview:")
print(df.head())

print("\nDataset shape:", df.shape)


# 2. Calculate historical driver behaviour
driver_history = defaultdict(
    lambda: {
        "accepted": 0,
        "offers": 0,
        "recent": deque(maxlen=20),
    }
)

historical_offer_count = [0] * len(df)
historical_acceptance_rate = [0.5] * len(df)
recent_acceptance_rate = [0.5] * len(df)

for timestamp, group in df.groupby("request_datetime", sort=True):

    # Calculate features using previous history
    for idx, row in group.iterrows():

        history = driver_history[row["driver_id"]]

        historical_offer_count[idx] = history["offers"]

        historical_acceptance_rate[idx] = (
            history["accepted"] / history["offers"]
            if history["offers"] > 0 else 0.5
        )

        recent_acceptance_rate[idx] = (
            sum(history["recent"]) / len(history["recent"])
            if history["recent"] else 0.5
        )

    # Update history after processing the timestamp
    for _, row in group.iterrows():

        history = driver_history[row["driver_id"]]
        accepted = int(row["accepted"])

        history["offers"] += 1
        history["accepted"] += accepted
        history["recent"].append(accepted)


df["historical_offer_count"] = historical_offer_count
df["historical_acceptance_rate"] = historical_acceptance_rate
df["recent_acceptance_rate"] = recent_acceptance_rate


# 3. Define features
features = [
    "distance_km",
    "fare_amount",
    "pickup_distance_km",
    "estimated_duration_min",
    "pickup_hour",
    "pickup_minute",
    "pickup_day_of_week",
    "historical_offer_count",
    "historical_acceptance_rate",
    "recent_acceptance_rate",
]

X = df[features].copy()

# Convert vehicle type into numerical values
X["vehicle_bike"] = (
    df["vehicle_type"] == "bike"
).astype(int)

y = df["accepted"]

print("\nFeatures used:")
print(list(X.columns))


# 4. Chronological train/test split
split_index = int(len(df) * 0.80)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

print("\nData split successfully!")
print("Training features shape:", X_train.shape)
print("Testing features shape:", X_test.shape)


# 5. Create Random Forest model
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1,
)


# 6. Train model
print("\nTraining Random Forest model...")

model.fit(X_train, y_train)


# 7. Predict on test data
y_pred = model.predict(X_test)


# 8. Evaluate model
print("\nModel Evaluation")

print(
    "Accuracy:",
    round(accuracy_score(y_test, y_pred), 4)
)

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0,
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# 9. Save trained model
os.makedirs("models", exist_ok=True)

joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully!")
print("Model path:", MODEL_PATH)
print("Features used:", list(model.feature_names_in_))

print("\nFeature Importance:")

importance = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values(ascending=False)

print(importance.round(4))