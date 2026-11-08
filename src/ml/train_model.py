
import pandas as pd
import os
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

# Load data
df = pd.read_csv("data/rides.csv")

# Check data
print("Dataset preview:")
print(df.head())

# Define numerical features
features = [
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

x_numerical_data = df[features]

# Convert vehicle type into numerical values
vehicle = pd.get_dummies(
    df["vehicle_type"],
    drop_first=True,
    dtype=int
)

# Combine features
X = pd.concat([x_numerical_data, vehicle], axis=1)

# Target variable
Y = df["accepted"]

# Split data: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    Y,
    test_size=0.2,
    random_state=42,
    stratify=Y
)

print("\nData split successfully!")
print("Training features shape:", X_train.shape)
print("Testing features shape:", X_test.shape)

# Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Predict on test data
y_pred = model.predict(X_test)

# Evaluate model
print("\nModel Evaluation")
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# Save trained model
os.makedirs("models", exist_ok=True)

joblib.dump(
    model,
    "models/ride_acceptance_model.joblib"
)

print("\nModel saved successfully!")
print("Features used:", list(X.columns))
