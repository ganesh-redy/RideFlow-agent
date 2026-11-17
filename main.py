from fastapi import FastAPI
from src.api.routes.raides import router as rides_router
from src.api.routes.maps import router as maps
from src.api.routes.food import router as food
from fastapi.responses import HTMLResponse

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
    </head>
    <body>
        <h2>RideFlow AI - Live GPS Tracking</h2>

        <button onclick="startTracking()">Start GPS</button>
        <button onclick="stopTracking()">Stop GPS</button>

        <p id="status">GPS not started</p>
        <pre id="output"></pre>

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

                    // Save the session ID from the first response
                    sessionId = data.session_id;

                    document.getElementById("output").textContent =
                        JSON.stringify({
                            latitude,
                            longitude,
                            accuracy,
                            session_id: sessionId,
                            backend_result: data.result
                        }, null, 2);

                    if (data.result.message === "GPS accuracy is too low. Location ignored.") {
                        document.getElementById("status").textContent =
                            "GPS received, but accuracy is too low.";
                    } else {
                        document.getElementById("status").textContent =
                            "GPS tracking active";
                    }

                } catch (error) {
                    document.getElementById("status").textContent =
                        "API error: " + error.message;
                } finally {
                    isSending = false;
                }
            }

            function startTracking() {
                if (!navigator.geolocation) {
                    alert("Geolocation is not supported.");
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

