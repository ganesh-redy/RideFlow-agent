
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from src.api.routes.raides import router as rides_router
from src.api.routes.maps import router as maps
from src.api.routes.food import router as food


app = FastAPI(title="RideFlow AI")

app.include_router(rides_router)
app.include_router(maps)
app.include_router(food)


@app.get("/")
def home():
    return {"message": "RideFlow AI backend is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/gps-test", response_class=HTMLResponse)
def gps_test():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>RideFlow AI - Live GPS Test</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>

    <body>

        <h2>RideFlow AI - Live GPS Tracking</h2>

        <button onclick="startTracking()">Start GPS</button>
        <button onclick="stopTracking()">Stop GPS</button>

        <p id="status">GPS not started</p>

        <h3>GPS Tracking Output</h3>
        <pre id="output"></pre>

        <h3>Food Recommendations</h3>
        <div id="recommendations"></div>

        <script>

            let watchId = null;
            let sessionId = null;
            let isSending = false;

            async function sendLocation(position) {

                if (isSending) return;

                isSending = true;

                const latitude = position.coords.latitude;
                const longitude = position.coords.longitude;
                const accuracy = position.coords.accuracy;

                try {

                    const response = await fetch(
                        "/food/track-location",
                        {
                            method: "POST",
                            headers: {
                                "Content-Type": "application/json"
                            },
                            body: JSON.stringify({
                                latitude: latitude,
                                longitude: longitude,
                                accuracy: accuracy,
                                session_id: sessionId
                            })
                        }
                    );

                    if (!response.ok) {
                        throw new Error(await response.text());
                    }

                    const data = await response.json();

                    // Save session ID from the backend
                    sessionId = data.session_id;

                    // Read tracking information
                    const tracking = data.tracking;

                    // Display GPS and backend information
                    document.getElementById("output").textContent =
                        JSON.stringify({
                            latitude: latitude,
                            longitude: longitude,
                            accuracy: accuracy,
                            session_id: sessionId,
                            tracking: tracking,
                            recommendations: data.recommendations
                        }, null, 2);

                    // Check GPS accuracy
                    if (
                        tracking.message ===
                        "GPS accuracy is too low. Location ignored."
                    ) {

                        document.getElementById("status").textContent =
                            "GPS received, but accuracy is too low.";

                    }

                    // Food discovery triggered
                    else if (tracking.search_due === true) {

                        document.getElementById("status").textContent =
                            "Food recommendations generated!";

                        displayRecommendations(
                            data.recommendations
                        );

                    }

                    // Normal GPS tracking
                    else {

                        document.getElementById("status").textContent =
                            "GPS tracking active. Remaining distance: " +
                            (tracking.remaining_distance_km ?? 0) +
                            " km";

                    }

                } catch (error) {

                    document.getElementById("status").textContent =
                        "API error: " + error.message;

                } finally {

                    isSending = false;

                }
            }


            // Display food recommendations
            function displayRecommendations(recommendations) {

                const container =
                    document.getElementById("recommendations");

                if (!recommendations || recommendations.length === 0) {
                    container.textContent =
                        "No food recommendations available.";
                    return;
                }

                container.innerHTML = "";

                recommendations.forEach(item => {

                    const card = document.createElement("div");

                    card.style.border = "1px solid #ccc";
                    card.style.padding = "12px";
                    card.style.marginBottom = "12px";
                    card.style.borderRadius = "8px";

                    const name = document.createElement("h3");
                    name.textContent = item.restaurant_name;

                    const food = document.createElement("p");
                    food.textContent =
                        "Suggested food: " + item.suggested_food;

                    const price = document.createElement("p");
                    price.textContent =
                        "Price: " +
                        (item.price !== null
                            ? "₹" + item.price
                            : "Not available");

                    const rating = document.createElement("p");
                    rating.textContent =
                        "Restaurant rating: " +
                        (item.restaurant_rating ?? "Not available");

                    const type = document.createElement("p");
                    type.textContent =
                        "Verification: " + item.recommendation_type;

                    const evidence = document.createElement("p");
                    evidence.textContent =
                        "Review evidence: " +
                        (item.review_evidence ?? "Not available");

                    const mapsLink = document.createElement("a");
                    mapsLink.href = item.restaurant_link || "#";
                    mapsLink.textContent = "Open in Google Maps";
                    mapsLink.target = "_blank";
                    mapsLink.rel = "noopener noreferrer";

                    card.appendChild(name);
                    card.appendChild(food);
                    card.appendChild(price);
                    card.appendChild(rating);
                    card.appendChild(type);
                    card.appendChild(evidence);
                    card.appendChild(mapsLink);

                    container.appendChild(card);

                });
            }


            // Start browser GPS tracking
            function startTracking() {

                if (!navigator.geolocation) {

                    alert("Geolocation is not supported by this browser.");
                    return;

                }

                if (watchId !== null) return;

                document.getElementById("status").textContent =
                    "Waiting for GPS permission...";

                watchId = navigator.geolocation.watchPosition(

                    sendLocation,

                    function(error) {

                        document.getElementById("status").textContent =
                            "GPS error: " + error.message;

                    },

                    {
                        enableHighAccuracy: true,
                        maximumAge: 0,
                        timeout: 10000
                    }

                );
            }


            // Stop browser GPS tracking
            function stopTracking() {

                if (watchId !== null) {

                    navigator.geolocation.clearWatch(watchId);
                    watchId = null;

                }

                document.getElementById("status").textContent =
                    "GPS tracking stopped";

            }

        </script>

    </body>
    </html>
    """
