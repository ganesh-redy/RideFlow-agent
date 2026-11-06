import pandas as pd
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
# load data 

df=pd.read_csv("data/rides.csv")

#check data
print(df.head())
# split the x data nd y data

features = [
    "distance_km",
    "fare_amount",
    "pickup_distance_km",
    "estimated_duration_min",
    "pickup_hour",
    "pickup_day_of_week",
    "pickup_latitude",
    "pickup_longitude",
]

x_numerical_data = df[features]

vehicle = pd.get_dummies(
    df["vehicle_type"],
    drop_first=True,
    dtype=int
)

X = pd.concat([x_numerical_data, vehicle], axis=1)
Y = df["accepted"]
print(Y)

# Split data: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X, Y, test_size=0.2, random_state=42
)

# Verify the setup
print("Data split successfully!")
print(f"Training features shape (X_train): {X_train.shape}")
print(f"Training target shape (y_train): {y_train.shape}")

# Create the Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

# Predict on test data
y_pred = model.predict(X_test)

# Evaluate the model
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))


# Save the trained model
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/ride_acceptance_model.joblib")

print("Model saved successfully!")