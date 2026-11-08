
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


# RideFlow AI – Development Documentation

**Date:** 8 November 2026  
**Next development session:** 9 November 2026

## 1. Project Objective

RideFlow AI is a ride intelligence prototype that predicts ride acceptance probability and recommends a better pickup time to passengers.

The current focus is Future Ride Planning.

## 2. Current Technology Stack

- Python 3.14
- FastAPI
- LangGraph
- Google Gemini (`gemini-3.5-flash-lite`)
- Scikit-learn
- Synthetic ride and driver data
- Google Maps Platform (future integration)
- PostgreSQL (planned)
- GKE (planned deployment)

## 3. Current Architecture

FastAPI `/rides/future`
→ Original ML prediction
→ LangGraph agent
→ Receive ride request
→ Generate alternative predictions
→ Compare predictions
→ Generate recommendation
→ Return result to FastAPI

## 4. LangGraph Nodes

### Node 1: receive_ride_request
- Receives passenger ride details.
- Normalizes pickup datetime to IST.

### Node 2: generate_predictions
- Generates four alternative pickup times.
- Uses `simulate_drivers()` to calculate acceptance probabilities.
- Returns alternative predictions.

Current offsets:
- 60 minutes before
- 30 minutes before
- 30 minutes after
- 45 minutes after

### Node 3: compare_predictions
- Combines original prediction and alternatives.
- Uses Gemini through `llm.invoke()` for comparison analysis.
- Uses Python to select the highest probability.
- Prefers the original requested time when probabilities are equal.

### Node 4: generate_recommendation
- Uses Gemini through `llm.invoke()`.
- Generates one friendly recommendation.
- Does not automatically book a ride.

## 5. Current Development Status

Completed:
- ML prediction API.
- Driver simulation.
- Future ride API endpoint.
- LangGraph workflow with four nodes.
- Gemini integration.
- Alternative pickup-time prediction.
- FastAPI-to-LangGraph state passing.

Pending:
- Finalize `FutureRideState`.
- Verify original probability is passed into LangGraph.
- Complete Gemini comparison node.
- Remove duplicate Gemini invocation.
- Test original-time tie-breaking.
- Verify complete API response.
- Test error handling.

## 6. Tomorrow's Plan – 9 November

### Morning: 7:30–8:10 AM
1. Review LangGraph state.
2. Understand comparison node.
3. Implement Gemini comparison.
4. Test probability selection and tie-breaking.

### Morning: 10:30–11:30 AM
1. Test all four nodes.
2. Run complete graph.
3. Integrate output with FastAPI.
4. Test `/rides/future` using curl.
5. Review terminal output and API response.

## 7. Important Business Rules

1. Original pickup time must be included in the comparison.
2. Four alternatives must be compared with the original.
3. Highest probability wins.
4. If probabilities are equal, prefer the original requested time.
5. Past pickup times must not be recommended.
6. Gemini must not invent or modify probabilities.
7. Future ride planning must not trigger `/rides/book`.

## 8. Development Approach

- Work one step at a time.
- Preserve the existing project structure.
- Test the agent independently before adding more API functionality.
- Review terminal output before proceeding.
- Avoid unnecessary files and architectural changes.

**Current milestone:** Complete and validate the Future Ride Planning Agent.