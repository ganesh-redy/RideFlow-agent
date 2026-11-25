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

function getVehicleIcon(vehicleType, heading = 0) {
  const isWalk = String(vehicleType).toLowerCase() === "walk";
  const isAuto = String(vehicleType).toLowerCase() === "auto";
  const color = isWalk ? "#16A085" : isAuto ? "#E89B22" : "#2878F0";

  // A compact vehicle pictogram rendered as an SVG map marker.
  const vehicleShape = isWalk
    ? `<circle cx="24" cy="10" r="4" fill="white"/><path d="M21 17h7l5 9h-5l-3-5-3 8h-6l4-12h-4z" fill="white"/><path d="M17 30l-4 8m13-8 5 8" stroke="white" stroke-width="3" stroke-linecap="round"/>`
    : isAuto
      ? `<path d="M10 20l3-8h22l4 8 3 3v12h-5v-4H15v4h-5V23z" fill="white"/><path d="M17 15l-2 6h18l-2-6z" fill="${color}"/><circle cx="17" cy="32" r="3" fill="${color}"/><circle cx="35" cy="32" r="3" fill="${color}"/>`
      : `<circle cx="14" cy="31" r="6" fill="none" stroke="white" stroke-width="3"/><circle cx="36" cy="31" r="6" fill="none" stroke="white" stroke-width="3"/><path d="M14 31l8-13 8 13H14l8-13h9l5 13M25 18h-5m14 0h5" fill="none" stroke="white" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`;

  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="52" height="52" viewBox="0 0 48 48">
      <g transform="rotate(${heading} 24 24)">
        <circle cx="24" cy="24" r="21" fill="${color}" stroke="#ffffff" stroke-width="3"/>
        ${vehicleShape}
      </g>
    </svg>
  `;

  return {
    url: `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`,
    scaledSize: new window.google.maps.Size(48, 48),
    anchor: new window.google.maps.Point(24, 24),
  };
}

export default function GoogleMap({
  rideDetails,
  foodRecommendations = [],
  onRestaurantSelect,
  currentLocation = null,
  trackingActive = false,
  vehicleType = "Bike",
}) {
  const mapElementRef = useRef(null);
  const mapRef = useRef(null);
  const vehicleMarkerRef = useRef(null);
  const remainingRouteRef = useRef(null);
  const routePathRef = useRef([]);
  const geometryRef = useRef(null);
  const previousLocationRef = useRef(null);
  const [mapError, setMapError] = useState("");
  const latestCurrentLocationRef = useRef(currentLocation);
  latestCurrentLocationRef.current = currentLocation;

  useEffect(() => {
    let cancelled = false;

    async function initializeMap() {
      try {
        if (!rideDetails) return;

        const { Map, geometry } = await loadGoogleMaps();

        if (cancelled || !mapElementRef.current) return;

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

        if (!isValidCoordinate(pickup) || !isValidCoordinate(destination)) {
          console.error("Invalid map route data:", rideDetails);
          throw new Error("Invalid pickup or destination coordinates.");
        }

        const map = new Map(mapElementRef.current, {
          center: pickup,
          zoom: 13,
          mapTypeControl: false,
          streetViewControl: false,
          fullscreenControl: false,
          zoomControl: true,
        });

        mapRef.current = map;
        geometryRef.current = geometry;

        const bounds = new window.google.maps.LatLngBounds();

        new window.google.maps.Marker({
          map,
          position: pickup,
          title: "Pickup",
          label: "P",
        });

        new window.google.maps.Marker({
          map,
          position: destination,
          title: "Destination",
          label: "D",
        });

        bounds.extend(pickup);
        bounds.extend(destination);

        const encodedPolyline = rideDetails.encoded_polyline;
        let routePath = [];

        if (encodedPolyline) {
          routePath = geometry.encoding.decodePath(encodedPolyline);
          routePathRef.current = routePath;

          const initialLiveLocation = latestCurrentLocationRef.current;
          let initialPath = routePath;

          if (initialLiveLocation) {
            const liveLat = Number(initialLiveLocation.lat ?? initialLiveLocation.latitude);
            const liveLng = Number(initialLiveLocation.lng ?? initialLiveLocation.longitude);

            if (Number.isFinite(liveLat) && Number.isFinite(liveLng)) {
              const livePoint = new window.google.maps.LatLng(liveLat, liveLng);
              let nearestIndex = 0;
              let nearestDistance = Number.POSITIVE_INFINITY;

              routePath.forEach((point, index) => {
                const distance = geometry.spherical.computeDistanceBetween(livePoint, point);
                if (distance < nearestDistance) {
                  nearestDistance = distance;
                  nearestIndex = index;
                }
              });

              initialPath = routePath.slice(nearestIndex);
              if (initialPath.length === 1) initialPath.push(routePath[routePath.length - 1]);
            }
          }

          remainingRouteRef.current = new window.google.maps.Polyline({
            map,
            path: initialPath,
            geodesic: true,
            strokeColor: "#2878F0",
            strokeOpacity: 0.95,
            strokeWeight: 5,
          });

          routePath.forEach((point) => bounds.extend(point));
        } else {
          routePathRef.current = [];
          remainingRouteRef.current = null;
        }

        const startPosition = routePath[0] || pickup;
        const initialLiveLocation = latestCurrentLocationRef.current;
        const initialVehiclePosition = initialLiveLocation
          ? {
              lat: Number(initialLiveLocation.lat ?? initialLiveLocation.latitude),
              lng: Number(initialLiveLocation.lng ?? initialLiveLocation.longitude),
            }
          : startPosition;
        vehicleMarkerRef.current = new window.google.maps.Marker({
          map,
          position:
            Number.isFinite(initialVehiclePosition.lat) &&
            Number.isFinite(initialVehiclePosition.lng)
              ? initialVehiclePosition
              : startPosition,
          title: `${vehicleType} location`,
          icon: getVehicleIcon(vehicleType),
          zIndex: 1000,
        });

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
        console.error("Google Maps initialization failed:", error);

        if (!cancelled) {
          setMapError(error.message || "Unable to load Google Maps.");
        }
      }
    }

    initializeMap();

    return () => {
      cancelled = true;
      mapRef.current = null;
      vehicleMarkerRef.current = null;
      remainingRouteRef.current = null;
      routePathRef.current = [];
      geometryRef.current = null;
      previousLocationRef.current = null;
    };
  }, [rideDetails, foodRecommendations, onRestaurantSelect, vehicleType]);

  // Move the vehicle marker and remove the completed section of the route.
  useEffect(() => {
    if (!currentLocation || !mapRef.current || !vehicleMarkerRef.current) return;

    const latitude = Number(currentLocation.lat ?? currentLocation.latitude);
    const longitude = Number(currentLocation.lng ?? currentLocation.longitude);

    if (
      !Number.isFinite(latitude) ||
      !Number.isFinite(longitude) ||
      latitude < -90 ||
      latitude > 90 ||
      longitude < -180 ||
      longitude > 180
    ) {
      return;
    }

    const current = new window.google.maps.LatLng(latitude, longitude);
    const previous = previousLocationRef.current;
    let heading = 0;

    if (previous && geometryRef.current?.spherical) {
      heading = geometryRef.current.spherical.computeHeading(previous, current);
    }

    previousLocationRef.current = current;

    vehicleMarkerRef.current.setPosition(current);
    vehicleMarkerRef.current.setIcon(getVehicleIcon(vehicleType, heading));
    vehicleMarkerRef.current.setTitle(
      trackingActive ? `${vehicleType} · Live location` : `${vehicleType} location`
    );

    const routePath = routePathRef.current;
    const geometry = geometryRef.current;

    if (routePath.length > 1 && geometry?.spherical && remainingRouteRef.current) {
      let nearestIndex = 0;
      let nearestDistance = Number.POSITIVE_INFINITY;

      routePath.forEach((point, index) => {
        const distance = geometry.spherical.computeDistanceBetween(current, point);
        if (distance < nearestDistance) {
          nearestDistance = distance;
          nearestIndex = index;
        }
      });

      // Keep the route visible from the closest point to the destination.
      const remainingPath = routePath.slice(nearestIndex);
      if (remainingPath.length === 1) {
        remainingPath.push(routePath[routePath.length - 1]);
      }
      remainingRouteRef.current.setPath(remainingPath);
    }

    if (trackingActive) {
      mapRef.current.panTo(current);
    }
  }, [currentLocation, trackingActive, vehicleType]);

  return (
    <div className="google-map-wrapper">
      {mapError && <p className="map-error">{mapError}</p>}
      <div
        ref={mapElementRef}
        className="google-map"
        role="application"
        aria-label="Ride route, live vehicle location and nearby restaurants map"
      />
    </div>
  );
}
