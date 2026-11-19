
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




Period: 15--16 November 2026
Focus: Google Places API, Google Routes API, and the ride-estimation
endpoint
1. What we built
We connected pickup/destination lookup with route calculation and
exposed the result through FastAPI:

POST /rides/estimate

Example request:
{
  "origin": "Madhapur, Hyderabad",
  "destination": "Gachibowli, Hyderabad"
}
The endpoint returns the ride details needed by the next prediction
step.
2. Remember the flow
Places finds → Routes calculates → Service combines → Estimate returns
→ Predict decides.
1. Places API -- Find: Autocomplete resolves a place name to a
   Place ID. Place Details retrieves its name, formatted address,
   latitude, and longitude.
2. Routes API -- Calculate: compute_route() receives pickup and
   destination coordinates and returns distance, estimated duration,
   and encoded polyline.
3. Service -- Combine: get_route_coordinates() calls the Places
   functions, passes their coordinates to compute_route(), and
   returns both place and route details.
4. Estimate -- Return: /rides/estimate calls
   get_route_coordinates() once, calculates the prototype fare, and
   returns the complete ride details.
5. Predict -- Decide: The next stage will map the estimate result
   to the existing /rides/predict request.
3. Function responsibilities
  Function / endpoint                 Responsibility
  autocomplete_place()              Gets a Place ID from a place name

  get_place_details()               Gets name, address, latitude,
longitude

  compute_route()                   Gets distance, duration, encoded
polyline

  get_route_coordinates()           Orchestrates Places + Routes and
combines their results
POST /rides/estimate              Builds and returns the complete
ride estimate
Important: compute_route() is called inside
get_route_coordinates(). The /estimate endpoint should not call
compute_route() a second time.
4. Combined service result
get_route_coordinates() needs to return this structure:
return {
    "origin_details": origin_details,
    "dest_details": destination_details,
    "distance_km": route_result["distance_km"],
    "duration_minutes": route_result["duration_minutes"],
    "encoded_polyline": route_result["encoded_polyline"]
}
The endpoint reads these exact keys. If the service does not return
distance_km, Python raises a KeyError.
5. Fare calculation
We retained the existing prototype formula:
fare = round(30 + distance_km * random.uniform(8, 15), 2)
This is a synthetic estimate for the prototype, not an official Rapido
fare. The amount can vary between requests because random.uniform()
generates a new per-kilometre rate.
6. Successful test
Request tested:
curl -X POST \
  'http://127.0.0.1:8000/rides/estimate' \
  -H 'Content-Type: application/json' \
  -d '{
    "origin": "Madhapur, Hyderabad",
    "destination": "Gachibowli, Hyderabad"
  }'
Successful response values:

  Field                               Test result
  Pickup                                 Madhapur
Destination                          Gachibowli
Distance                                8.08 km
Duration                          25.02 minutes
Fare                                    ₹144.81
Pickup latitude                      17.4485835
Pickup longitude                     78.3908035
Destination latitude                 17.4400802
Destination longitude                78.3489168
Encoded polyline          Returned successfully

The response also included formatted addresses and the encoded polyline.
7. Error encountered and fix
The endpoint initially returned:
{"detail": "'distance_km'"}
This was a Python KeyError: the endpoint tried to read
result["distance_km"], but the service initially returned only
origin_details and dest_details.

Fix: Include distance_km, duration_minutes, and
encoded_polyline from the Routes API result in the dictionary returned
by get_route_coordinates().
8. Details returned by /rides/estimate
The ride_details object contains:
- pickup and destination
- pickup_address and destination_address
- pickup_latitude and pickup_longitude
- destination_latitude and destination_longitude
- distance_km
- duration_minutes
- fare_amount
- encoded_polyline
These fields will support the next stage: sending the appropriate values
to /rides/predict.
9. Next task
Connect /rides/estimate to the existing /rides/predict flow.

  Estimate response    Predict request
  pickup             from_location
destination        to_location
distance_km        distance_km
fare_amount        fare_amount
duration_minutes   estimated_duration_min
pickup_latitude    pickup_latitude
pickup_longitude   pickup_longitude

The prediction request also requires vehicle_type and
pickup_datetime, which must be supplied separately.

Do not change the existing ML model or driver-simulation logic for this
integration. First inspect the current prediction request schema, then
map the estimate response to it.
10. Quick revision -- explain it from memory
Try to say these four sentences without looking:
1. Places API finds the place and gives its coordinates.
2. Routes API uses the coordinates to calculate distance, duration, and
   polyline.
3. get_route_coordinates() combines place details and route details.
4. /rides/estimate calculates the prototype fare and returns complete
   ride details for /rides/predict.
If you can explain these four steps, you understand the work completed
in this session.


RideFlow AI --- Development Journal
Session date: 20 November 2026
Focus: GPS-based food discovery trigger
Work completed
1. Reviewed src/food_discovery/route_utils.py.
2. Confirmed FoodDiscoveryTracker already defaults to
   interval_km=2.0; no interval edit was required.
3. Confirmed separately created trackers receive different UUID session
   IDs.
4. Ran python -m src.food_discovery.test_tracker.
5. Tested coordinates (17.4933, 78.3965) and (17.5113, 78.3965)
   with 10 m accuracy.
6. The second update calculated 2.002 km and returned
   search_due=True; remaining distance was 0.002 km.
Current tracker behaviour
- Ignores updates with GPS accuracy greater than 50 metres.
- Records the first valid coordinate.
- Calculates Haversine distance between consecutive accepted
  coordinates.
- Accumulates distance and triggers when it reaches 2 km.
- Maintains a unique session ID per tracker.
Known limitation
The current code subtracts only one interval per GPS update. If one
update crosses multiple 2 km intervals (for example, a 4.5 km jump), it
returns only one trigger and leaves 2.5 km accumulated. This was
identified but not changed. We must address and test large GPS jumps
before live use.
Not completed in this session
- GPS endpoint is not connected to the LangGraph food agent.
- Browser GPS integration is pending.
- React ride/food UI is not built.
- Full end-to-end ride-to-food test is pending.
Next session --- immediate task
Inspect src/api/routes/food.py before editing.
1. Review the existing /food/track-location endpoint and tracker
   session storage.
2. Invoke the existing LangGraph food agent only when
   update_location() returns search_due=True.
3. Pass the latest latitude and longitude to the food agent.
4. Return recommendations with tracker status.
5. Handle agent failures without losing the tracker session.
6. Prevent duplicate/overlapping agent invocations for one ride.
7. Test with simulated GPS updates before connecting browser GPS.
Step-by-step remaining roadmap
Phase A --- GPS-to-agent backend
- [ ] Inspect src/api/routes/food.py.
- [ ] Connect the 2 km trigger to the food agent.
- [ ] Pass current GPS coordinates to the agent.
- [ ] Return recommendations from the endpoint.
- [ ] Handle errors and duplicate invocations.
- [ ] Test approximately 2 km, 4 km, 6 km, and 8 km triggers.
- [ ] Test poor accuracy and large GPS jumps.
- [ ] Add ride-stop/session cleanup.
Phase B --- Validate food results
- [ ] Validate Gemini output as structured JSON.
- [ ] Check dish names and prices against actual menu data.
- [ ] Check review evidence against retrieved review text.
- [ ] Keep restaurant ratings distinct from dish ratings.
- [ ] Clearly label menu-verified, review-mentioned, and unverified
  suggestions.
Phase C --- React UI
- [ ] Display pickup, destination, route, and current location on
  Google Maps.
- [ ] Send browser GPS updates to FastAPI.
- [ ] Show distance travelled and progress to the next 2 km trigger.
- [ ] Display food recommendations and source-backed prices/links.
Phase D --- End-to-end and deployment
- [ ] Test browser GPS → FastAPI → tracker → LangGraph → UI.
- [ ] Test ride start, repeated discovery, and ride stop.
- [ ] Review logging, API-key handling, rate limits, and errors.
- [ ] Deploy to the GCP VM after local end-to-end validation.
Handoff: Last verified state is a passing 2.002 km simulated
trigger. Next file to inspect is src/api/routes/food.py.

Workflow: One step at a time: inspect, make one focused change,
test, and review terminal output before continuing.