
import { useEffect, useRef, useState } from "react";
import { setOptions, importLibrary } from "@googlemaps/js-api-loader";

let mapsLoadingPromise;

function loadGoogleMaps() {
  if (!mapsLoadingPromise) {
    const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY;

    if (!apiKey) {
      return Promise.reject(
        new Error("Google Maps API key is missing from frontend/.env")
      );
    }

    setOptions({ key: apiKey, v: "weekly" });

    mapsLoadingPromise = Promise.all([
      importLibrary("maps"),
      importLibrary("geometry"),
    ]).then(([mapsLibrary, geometryLibrary]) => ({
      Map: mapsLibrary.Map,
      geometry: geometryLibrary,
    }));
  }

  return mapsLoadingPromise;
}

export default function GoogleMap({
  rideDetails,
  foodRecommendations = [],
  onRestaurantSelect,
}) {
  const mapElementRef = useRef(null);
  const [mapError, setMapError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function initializeMap() {
      try {
        if (!rideDetails) return;

        const { Map, geometry } = await loadGoogleMaps();

        if (cancelled || !mapElementRef.current) return;

        // Support both existing Book Ride and independent Maps responses.
        const pickup = {
          lat: Number(
            rideDetails.pickup_latitude ??
            rideDetails.origin?.latitude ??
            rideDetails.origin_details?.latitude
          ),
          lng: Number(
            rideDetails.pickup_longitude ??
            rideDetails.origin?.longitude ??
            rideDetails.origin_details?.longitude
          ),
        };

        const destination = {
          lat: Number(
            rideDetails.destination_latitude ??
            rideDetails.destination?.latitude ??
            rideDetails.dest_details?.latitude
          ),
          lng: Number(
            rideDetails.destination_longitude ??
            rideDetails.destination?.longitude ??
            rideDetails.dest_details?.longitude
          ),
        };

        const isValidCoordinate = (point) =>
          Number.isFinite(point.lat) &&
          Number.isFinite(point.lng) &&
          point.lat >= -90 &&
          point.lat <= 90 &&
          point.lng >= -180 &&
          point.lng <= 180;

        if (
          !isValidCoordinate(pickup) ||
          !isValidCoordinate(destination)
        ) {
          console.error("Invalid map route data:", rideDetails);

          throw new Error(
            "Invalid pickup or destination coordinates."
          );
        }

        const map = new Map(mapElementRef.current, {
          center: pickup,
          zoom: 13,
          mapTypeControl: false,
          streetViewControl: false,
          fullscreenControl: false,
          zoomControl: true,
        });

        const bounds = new window.google.maps.LatLngBounds();

        // Pickup marker
        new window.google.maps.Marker({
          map,
          position: pickup,
          title: "Pickup",
          label: "P",
        });

        // Destination marker
        new window.google.maps.Marker({
          map,
          position: destination,
          title: "Destination",
          label: "D",
        });

        bounds.extend(pickup);
        bounds.extend(destination);

        // Draw route using encoded Google polyline.
        const encodedPolyline = rideDetails.encoded_polyline;

        if (encodedPolyline) {
          const routePath =
            geometry.encoding.decodePath(encodedPolyline);

          new window.google.maps.Polyline({
            map,
            path: routePath,
            geodesic: true,
            strokeColor: "#2878F0",
            strokeOpacity: 0.9,
            strokeWeight: 5,
          });

          routePath.forEach((point) => bounds.extend(point));
        }

        // Group food recommendations by restaurant.
        const restaurants = new window.Map();

        foodRecommendations.forEach((item) => {
          const restaurantId = item.restaurant_id;

          const latitude = Number(item.latitude);
          const longitude = Number(item.longitude);

          if (
            !restaurantId ||
            !Number.isFinite(latitude) ||
            !Number.isFinite(longitude) ||
            latitude < -90 ||
            latitude > 90 ||
            longitude < -180 ||
            longitude > 180
          ) {
            return;
          }

          if (!restaurants.has(restaurantId)) {
            restaurants.set(restaurantId, {
              id: restaurantId,
              name: item.restaurant_name,
              latitude,
              longitude,
              recommendations: [],
            });
          }

          restaurants.get(restaurantId).recommendations.push(item);
        });

        // Add one marker per restaurant.
        restaurants.forEach((restaurant) => {
          const marker = new window.google.maps.Marker({
            map,
            position: {
              lat: restaurant.latitude,
              lng: restaurant.longitude,
            },
            title: restaurant.name,
            icon: {
              path: window.google.maps.SymbolPath.CIRCLE,
              fillColor: "#E53935",
              fillOpacity: 1,
              strokeColor: "#FFFFFF",
              strokeWeight: 2,
              scale: 9,
            },
            zIndex: 100,
          });

          marker.addListener("click", () => {
            onRestaurantSelect?.(restaurant);
          });

          bounds.extend({
            lat: restaurant.latitude,
            lng: restaurant.longitude,
          });
        });

        if (!cancelled) {
          map.fitBounds(bounds);
          setMapError("");
        }
      } catch (error) {
        console.error(
          "Google Maps initialization failed:",
          error
        );

        if (!cancelled) {
          setMapError(
            error.message || "Unable to load Google Maps."
          );
        }
      }
    }

    initializeMap();

    return () => {
      cancelled = true;
    };
  }, [rideDetails, foodRecommendations, onRestaurantSelect]);

  return (
    <div className="google-map-wrapper">
      {mapError && (
        <p className="map-error">{mapError}</p>
      )}

      <div
        ref={mapElementRef}
        className="google-map"
        role="application"
        aria-label="Ride route and nearby restaurants map"
      />
    </div>
  );
}
