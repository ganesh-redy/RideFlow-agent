
import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)


# Dataset paths
DATA_PATH = "data/driver_ride_history.csv"
NEW_MODEL_PATH = "models/ride_acceptance_model_v2.joblib"


# 1. Load historical driver dataset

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


# 2. Generate historical driver features

# Number of previous offers for each driver
df["driver_previous_offers"] = (
    df.groupby("driver_id").cumcount()
)

# Number of previously accepted offers
previous_accepted = (
    df.groupby("driver_id")["accepted"]
    .transform(
        lambda values: values.shift().expanding().sum()
    )
    .fillna(0)
)

# Historical acceptance rate
df["driver_previous_acceptance_rate"] = (
    previous_accepted
    / df["driver_previous_offers"].replace(0, 1)
)


# 3. Prepare common ride features

ride_features = [
    "distance_km",
    "fare_amount",
    "pickup_distance_km",
    "estimated_duration_min",
    "pickup_hour",
    "pickup_minute",
    "pickup_day_of_week",
    "pickup_latitude",
    "pickup_longitude",
]

# Convert vehicle type into numerical values
vehicle = pd.get_dummies(
    df["vehicle_type"],
    drop_first=True,
    dtype=int,
)

# Baseline features: ride details + vehicle
X_baseline = pd.concat(
    [
        df[ride_features],
        vehicle,
    ],
    axis=1,
)

# Enhanced features: baseline + driver history
history_features = [
    "driver_previous_offers",
    "driver_previous_acceptance_rate",
]

X_enhanced = pd.concat(
    [
        X_baseline,
        df[history_features],
    ],
    axis=1,
)

# Target variable
Y = df["accepted"]


# 4. Chronological train/test split

split_index = int(len(df) * 0.80)

X_baseline_train = X_baseline.iloc[:split_index]
X_baseline_test = X_baseline.iloc[split_index:]

X_enhanced_train = X_enhanced.iloc[:split_index]
X_enhanced_test = X_enhanced.iloc[split_index:]

y_train = Y.iloc[:split_index]
y_test = Y.iloc[split_index:]

print("\nData split successfully!")
print("Training records:", len(y_train))
print("Testing records:", len(y_test))

print(
    "Training date range:",
    df["request_datetime"].iloc[0],
    "to",
    df["request_datetime"].iloc[split_index - 1],
)

print(
    "Testing date range:",
    df["request_datetime"].iloc[split_index],
    "to",
    df["request_datetime"].iloc[-1],
)


# 5. Train baseline model

print("\nTraining baseline model...")

baseline_model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
)

baseline_model.fit(
    X_baseline_train,
    y_train,
)

baseline_predictions = baseline_model.predict(
    X_baseline_test
)


# 6. Train enhanced model

print("\nTraining enhanced model...")

enhanced_model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
)

enhanced_model.fit(
    X_enhanced_train,
    y_train,
)

enhanced_predictions = enhanced_model.predict(
    X_enhanced_test
)


# 7. Evaluation function

def evaluate_model(name, actual, predictions):

    print("\n================================")
    print(name)
    print("================================")

    print(
        "Accuracy:",
        round(accuracy_score(actual, predictions), 4),
    )

    print(
        "Precision:",
        round(
            precision_score(
                actual,
                predictions,
                zero_division=0,
            ),
            4,
        ),
    )

    print(
        "Recall:",
        round(
            recall_score(
                actual,
                predictions,
                zero_division=0,
            ),
            4,
        ),
    )

    print(
        "F1 Score:",
        round(
            f1_score(
                actual,
                predictions,
                zero_division=0,
            ),
            4,
        ),
    )

    print("\nClassification Report:")
    print(
        classification_report(
            actual,
            predictions,
            zero_division=0,
        )
    )


# 8. Compare both models on the same test records

evaluate_model(
    "BASELINE MODEL EVALUATION",
    y_test,
    baseline_predictions,
)

evaluate_model(
    "ENHANCED MODEL EVALUATION",
    y_test,
    enhanced_predictions,
)


# 9. Save enhanced model separately

os.makedirs("models", exist_ok=True)

joblib.dump(
    enhanced_model,
    NEW_MODEL_PATH,
)

print("\nEnhanced model saved successfully!")
print("Model path:", NEW_MODEL_PATH)
print(
    "Model features:",
    list(enhanced_model.feature_names_in_),
)
