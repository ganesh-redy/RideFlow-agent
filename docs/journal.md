
# RideFlow AI — Development Journal

## Session 1: Local Backend Setup

**Date:** November 2, 2026

### Completed
- Created the project directory and opened it in VS Code.
- Created and activated a Python virtual environment using Python 3.14.7.
- Upgraded pip to version 26.2.2.
- Confirmed FastAPI and Uvicorn are installed.
- Created the FastAPI application in the project root (`main.py`).
- Started the local development server using Uvicorn.
- Verified the root endpoint responds successfully.
- Added and verified the `/health` endpoint, which returns a healthy status.

### Current Status
The RideFlow AI backend runs locally and its health check is successful.

### Next
Continue building the backend foundation for ride acceptance prediction.




- Created the rides API router in `src/api/routes/raides.py`.
- Connected the rides router to the root FastAPI application.
- Added and tested `GET /rides/`.
- Confirmed the endpoint returns `{"message": "List of rides"}` locally.



## Ride Acceptance Prediction — Dataset and API Update

**Date:** 2026-11-05

### Completed
- Updated `src/ml/generate_data.py` to generate 2,000 synthetic ride records.
- Added pickup time features: `pickup_hour` and `pickup_day_of_week`.
- Added pickup location features: `pickup_latitude` and `pickup_longitude` around Hyderabad.
- Updated the synthetic acceptance score to include peak-hour, weekend, and latitude-based location bonuses.
- Updated `src/ml/train_model.py` to train using all 9 model features, including vehicle type encoding.
- Retrained and saved the model to `models/ride_acceptance_model.joblib`.
- Updated `src/api/routes/raides.py` to accept and validate the new pickup time and location fields.
- Successfully tested `POST /rides/predict` with the updated model.

### Model Evaluation
- Training samples: 1,600
- Test samples: 400
- Accuracy: 66.75%
- Accepted rides F1-score: 0.76
- Rejected rides F1-score: 0.44

### API Test
**Request features:**
- Distance: 5 km
- Fare: ₹60
- Pickup distance: 1 km
- Estimated duration: 15 minutes
- Vehicle: bike
- Pickup time: 09:00
- Day of week: 2 (Wednesday, using Monday = 0)
- Pickup coordinates: 17.472914, 78.347715

**Response:**
- Predicted acceptance probability: 88%
- Predicted acceptance: `true`

### Notes
- The dataset and acceptance rules are synthetic and intended for prototyping.
- Model metrics do not establish real-world ride acceptance accuracy.
- Location effect currently uses a simplified latitude threshold; future work can model driver supply and demand more realistically.

### Next Step
Implement a five-driver simulation to compare driver-specific acceptance probabilities.



# Development Journal – 06 November 2026

## Today's Progress

### 1. Updated Ride Prediction API
- Added passenger pickup (`from_location`) and destination (`to_location`) fields.
- Added vehicle selection: Bike or Auto.
- Connected the API with `driver_simulation.py`.
- Generated a unique prediction ID using UUID.
- Stored passenger details and driver simulation results in `prediction_store`.

### 2. Implemented Multiple-User Prediction Storage
- Used a unique prediction ID for every ride prediction.
- Stored each passenger's ride details and five-driver simulation results separately.
- Ensured booking can retrieve the same simulated driver results.

### 3. Implemented Ride Booking API
Created `POST /rides/book`.

Features:
- Retrieves prediction using prediction ID.
- Selects the best matching simulated driver.
- Checks the 70% approval threshold.
- Generates a unique booking ID.
- Stores booking details in `booking_store`.
- Returns driver name, driver ID, vehicle type, pickup distance, estimated pickup duration and route details.

### 4. Implemented Duplicate Booking Protection
- Added `booking_store`.
- Added a check to prevent booking the same prediction ID more than once.
- Returns HTTP 409 Conflict for duplicate booking requests.

*Duplicate booking protection is implemented; the repeated-request test is pending.*

### 5. API Testing

**Prediction API:** Successfully tested.

Example acceptance probability: 58%.

**Booking API:** Successfully tested.

| Field | Test result |
|---|---|
| Booking status | Approved |
| Driver name | Yash |
| Driver ID | 63 |
| Vehicle | Bike |
| Pickup distance | 1.73 km |
| Pickup duration | 5.6 minutes |
| From | KPHB |
| To | Gachibowli |

Both `/rides/predict` and `/rides/book` returned successful responses.

## Current Status

- [x] Five-driver simulation
- [x] Vehicle-based driver filtering
- [x] Random Forest predictions
- [x] Average acceptance probability
- [x] Prediction ID generation
- [x] Multiple-user prediction storage
- [x] Booking API
- [x] Booking ID generation
- [x] Duplicate booking protection implementation
- [x] Successful prediction and booking API tests
- [ ] Test duplicate booking request
- [ ] Implement booking status retrieval
- [ ] Add prediction expiration

## Next Session

Continue with duplicate booking protection testing, followed by booking status retrieval using booking ID.

**Development milestone:** Successfully implemented the ride prediction and simulated booking workflow using FastAPI and Random Forest.