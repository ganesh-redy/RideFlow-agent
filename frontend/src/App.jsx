
import { useEffect, useRef, useState } from 'react'
import './App.css'
import GoogleMap from './GoogleMap'

// Google Places autocomplete component
function LocationField({
  label,
  value,
  onChange,
  onPlaceSelect,
  placeholder,
}) {
  const [query, setQuery] = useState('')
  const [suggestions, setSuggestions] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (query.trim().length < 2) {
      setSuggestions([])
      setLoading(false)
      return
    }

    const controller = new AbortController()

    const timer = setTimeout(async () => {
      setLoading(true)

      try {
        const response = await fetch(
          `/maps/autocomplete?query=${encodeURIComponent(query.trim())}`,
          { signal: controller.signal }
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Location search failed')
        }

        setSuggestions(data.suggestions || [])
      } catch (error) {
        if (error.name !== 'AbortError') {
          console.error('Autocomplete error:', error)
          setSuggestions([])
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }, 400)

    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [query])

  const handleChange = (event) => {
    const newValue = event.target.value

    onChange(newValue)
    setQuery(newValue)
    onPlaceSelect('')
  }

  const handleSelect = (item) => {
    onChange(item.description)
    onPlaceSelect(item.place_id)
    setQuery('')
    setSuggestions([])
  }

  return (
    <div className="location-field">
      <label>{label}</label>

      <input
        value={value}
        onChange={handleChange}
        placeholder={placeholder}
        autoComplete="off"
      />

      {loading && (
        <p className="autocomplete-loading">
          Searching locations...
        </p>
      )}

      {suggestions.length > 0 && (
        <div className="suggestions-list">
          {suggestions.map((item) => (
            <button
              type="button"
              key={item.place_id}
              className="suggestion-item"
              onClick={() => handleSelect(item)}
            >
              <span>📍</span>

              <span>
                <strong>{item.main_text}</strong>
                <small>{item.secondary_text}</small>
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}


const RIDEFLOW_SESSION_KEY = 'rideflow-app-session-v1'

function readRideFlowSession() {
  try {
    const saved = sessionStorage.getItem(RIDEFLOW_SESSION_KEY)
    return saved ? JSON.parse(saved) : {}
  } catch (error) {
    console.warn('Unable to restore RideFlow session:', error)
    return {}
  }
}

function App() {
  const [savedSession] = useState(readRideFlowSession)
  const [activeTab, setActiveTab] = useState(savedSession.activeTab ?? 'book')
  const [vehicle, setVehicle] = useState(savedSession.vehicle ?? 'Bike')

  const [pickup, setPickup] = useState(savedSession.pickup ?? '')
  const [destination, setDestination] = useState(savedSession.destination ?? '')

  const [pickupPlaceId, setPickupPlaceId] = useState(savedSession.pickupPlaceId ?? '')
  const [destinationPlaceId, setDestinationPlaceId] = useState(savedSession.destinationPlaceId ?? '')

  const [gpsLoading, setGpsLoading] = useState(false)
  const [gpsError, setGpsError] = useState('')

  const [rideLoading, setRideLoading] = useState(false)
  const [rideError, setRideError] = useState('')
  const [rideEstimate, setRideEstimate] = useState(savedSession.rideEstimate ?? null)
  // Future Ride state
const [futurePickup, setFuturePickup] = useState(savedSession.futurePickup ?? '')
const [futureDestination, setFutureDestination] = useState(savedSession.futureDestination ?? '')
const [futureDate, setFutureDate] = useState(savedSession.futureDate ?? '')
const [futureTime, setFutureTime] = useState(savedSession.futureTime ?? '')
const [futureVehicle, setFutureVehicle] = useState(savedSession.futureVehicle ?? 'Bike')

const [futureLoading, setFutureLoading] = useState(false)
const [futureError, setFutureError] = useState('')
const [futureEstimate, setFutureEstimate] = useState(savedSession.futureEstimate ?? null)

  const [journeyStarted, setJourneyStarted] = useState(savedSession.journeyStarted ?? false)

  // Independent Maps tab state (separate from Book Ride)
  const [mapsOrigin, setMapsOrigin] = useState(savedSession.mapsOrigin ?? '')
  const [mapsDestination, setMapsDestination] = useState(savedSession.mapsDestination ?? '')
  const [mapsOriginPlaceId, setMapsOriginPlaceId] = useState(savedSession.mapsOriginPlaceId ?? '')
  const [mapsDestinationPlaceId, setMapsDestinationPlaceId] = useState(savedSession.mapsDestinationPlaceId ?? '')
  const [mapsOriginCoordinates, setMapsOriginCoordinates] = useState(savedSession.mapsOriginCoordinates ?? null)
  const [mapsDestinationCoordinates, setMapsDestinationCoordinates] = useState(savedSession.mapsDestinationCoordinates ?? null)
  const [mapsTravelMode, setMapsTravelMode] = useState(savedSession.mapsTravelMode ?? 'TWO_WHEELER')
  const [mapsRouteEstimate, setMapsRouteEstimate] = useState(savedSession.mapsRouteEstimate ?? null)
  const [mapsRouteLoading, setMapsRouteLoading] = useState(false)
  const [mapsRouteError, setMapsRouteError] = useState('')
  const [mapsGpsLoading, setMapsGpsLoading] = useState(false)
  const [mapsTrackingActive, setMapsTrackingActive] = useState(savedSession.mapsTrackingActive ?? false)
  const [currentGpsPosition, setCurrentGpsPosition] = useState(savedSession.currentGpsPosition ?? null)
  const [mapsMode, setMapsMode] = useState(savedSession.mapsMode ?? 'explore')
  // Food discovery tracking
const [foodRecommendations, setFoodRecommendations] = useState(savedSession.foodRecommendations ?? [])
const [foodTrackingStatus, setFoodTrackingStatus] = useState(
  savedSession.foodTrackingStatus ?? 'Waiting for GPS location...'
)
const [selectedRestaurant, setSelectedRestaurant] = useState(savedSession.selectedRestaurant ?? null)
const [showFoodCart, setShowFoodCart] = useState(savedSession.showFoodCart ?? false)

const foodSessionIdRef = useRef(savedSession.foodSessionId ?? null)
const foodRequestInProgressRef = useRef(false)

  // Keep the current app session when the browser reloads or restores this tab.
  // sessionStorage is tab-scoped and is cleared when the tab is closed.
  useEffect(() => {
    const session = {
      activeTab,
      vehicle,
      pickup,
      destination,
      pickupPlaceId,
      destinationPlaceId,
      rideEstimate,
      futurePickup,
      futureDestination,
      futureDate,
      futureTime,
      futureVehicle,
      futureEstimate,
      journeyStarted,
      mapsOrigin,
      mapsDestination,
      mapsOriginPlaceId,
      mapsDestinationPlaceId,
      mapsOriginCoordinates,
      mapsDestinationCoordinates,
      mapsTravelMode,
      mapsRouteEstimate,
      mapsTrackingActive,
      currentGpsPosition,
      mapsMode,
      foodRecommendations,
      foodTrackingStatus,
      selectedRestaurant,
      showFoodCart,
      foodSessionId: foodSessionIdRef.current,
    }

    try {
      sessionStorage.setItem(RIDEFLOW_SESSION_KEY, JSON.stringify(session))
    } catch (error) {
      console.warn('Unable to save RideFlow session:', error)
    }
  }, [
    activeTab,
    vehicle,
    pickup,
    destination,
    pickupPlaceId,
    destinationPlaceId,
    rideEstimate,
    futurePickup,
    futureDestination,
    futureDate,
    futureTime,
    futureVehicle,
    futureEstimate,
    journeyStarted,
    mapsOrigin,
    mapsDestination,
    mapsOriginPlaceId,
    mapsDestinationPlaceId,
    mapsOriginCoordinates,
    mapsDestinationCoordinates,
    mapsTravelMode,
    mapsRouteEstimate,
    mapsTrackingActive,
    currentGpsPosition,
    mapsMode,
    foodRecommendations,
    foodTrackingStatus,
    selectedRestaurant,
    showFoodCart,
  ])

  // Clear previous prediction when locations change
  const handlePickupChange = (value) => {
    setPickup(value)
    setRideEstimate(null)
    setJourneyStarted(false)
    setRideError('')
  }

  const handleDestinationChange = (value) => {
    setDestination(value)
    setRideEstimate(null)
    setJourneyStarted(false)
    setRideError('')
  }

  // Detect current GPS location
  const detectCurrentLocation = () => {
    if (!navigator.geolocation) {
      setGpsError('Geolocation is not supported by this browser.')
      return
    }

    setGpsLoading(true)
    setGpsError('')

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        try {
          const { latitude, longitude } = position.coords

          const response = await fetch(
            `/maps/reverse-geocode?latitude=${latitude}&longitude=${longitude}`
          )

          const data = await response.json()

          if (!response.ok) {
            throw new Error(
              data.detail || 'Unable to find your address.'
            )
          }

          setPickup(data.location.formatted_address)
          setPickupPlaceId('')
          setRideEstimate(null)
          setRideError('')
          setJourneyStarted(false)
        } catch (error) {
          setGpsError(error.message)
        } finally {
          setGpsLoading(false)
        }
      },
      (error) => {
        setGpsLoading(false)

        if (error.code === error.PERMISSION_DENIED) {
          setGpsError('Location permission denied. Please allow location access.')
        } else if (error.code === error.TIMEOUT) {
          setGpsError('Location request timed out. Please try again.')
        } else {
          setGpsError('Unable to retrieve your current location.')
        }
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0,
      }
    )
  }

  // Calculate ride fare and AI acceptance prediction
  const handleFindRide = async (selectedVehicle = vehicle) => {
    if (!pickup.trim() || !destination.trim()) {
      setRideError('Please enter both pickup and destination.')
      return
    }

    setRideLoading(true)
    setRideError('')
    setRideEstimate(null)

    try {
      const response = await fetch('/rides/estimate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          origin: pickup,
          destination: destination,
          vehicle_type: selectedVehicle.toLowerCase(),
          pickup_datetime: new Date().toISOString(),
          ride_type: 'normal',
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : JSON.stringify(data.detail || 'Ride estimation failed.')
        )
      }

      setRideEstimate(data)
    } catch (error) {
      setRideError(error.message || 'Unable to estimate your ride.')
    } finally {
      setRideLoading(false)
    }
  }
  // Calculate future ride prediction
const handleFutureRide = async () => {
  if (!futurePickup.trim() || !futureDestination.trim()) {
    setFutureError('Please enter pickup and destination.')
    return
  }

  if (!futureDate || !futureTime) {
    setFutureError('Please select your travel date and time.')
    return
  }

  const selectedDateTime = new Date(
    `${futureDate}T${futureTime}`
  )

  const now = new Date()
  const maximumPickupTime = new Date(now.getTime() + 24 * 60 * 60 * 1000)

  if (
    Number.isNaN(selectedDateTime.getTime()) ||
    selectedDateTime <= now
  ) {
    setFutureError('Please select a future date and time.')
    return
  }

  if (selectedDateTime > maximumPickupTime) {
    setFutureError('Please select a pickup time within the next 24 hours.')
    return
  }

  setFutureLoading(true)
  setFutureError('')
  setFutureEstimate(null)

  try {
    const response = await fetch('/rides/estimate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        origin: futurePickup,
        destination: futureDestination,
        vehicle_type: futureVehicle.toLowerCase(),
        pickup_datetime: selectedDateTime.toISOString(),
        ride_type: 'future',
      }),
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(
        typeof data.detail === 'string'
          ? data.detail
          : JSON.stringify(data.detail || 'Future ride prediction failed.')
      )
    }

    setFutureEstimate(data)

  } catch (error) {
    setFutureError(error.message || 'Unable to predict future ride.')
  } finally {
    setFutureLoading(false)
  }
}
  // Select vehicle and calculate its prediction
  const handleVehicleSelect = (item) => {
    setVehicle(item)
    setRideEstimate(null)
    setRideError('')
    setJourneyStarted(false)

    if (pickup.trim() && destination.trim()) {
      handleFindRide(item)
    }
  }

  // Resolve a selected Places ID to coordinates, then request an independent Maps route.
  const handleMapsRouteSearch = async () => {
    if (!mapsOrigin.trim() || !mapsDestination.trim()) {
      setMapsRouteError('Please enter both From and To locations.')
      return
    }

    setMapsRouteLoading(true)
    setMapsRouteError('')
    setMapsRouteEstimate(null)
    setMapsTrackingActive(false)
    setFoodRecommendations([])
    setSelectedRestaurant(null)
    foodSessionIdRef.current = null

    try {
      const resolveCoordinates = async (placeId, coordinates, fieldName) => {
        if (coordinates) return coordinates

        if (!placeId) {
          throw new Error(`Please select the ${fieldName} from the location suggestions.`)
        }

        const response = await fetch(
          `/maps/place-details?place_id=${encodeURIComponent(placeId)}`
        )
        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || `Unable to resolve ${fieldName} coordinates.`)
        }

        return {
          latitude: data.location.latitude,
          longitude: data.location.longitude,
        }
      }

     const [origin, destination] = await Promise.all([
  resolveCoordinates(
    mapsOriginPlaceId,
    mapsOriginCoordinates,
    'From location'
  ),
  resolveCoordinates(
    mapsDestinationPlaceId,
    mapsDestinationCoordinates,
    'To location'
  ),
])

// console.log('Maps origin coordinates:', origin)
// console.log('Maps destination coordinates:', destination)
// console.log('Selected travel mode:', mapsTravelMode)
console.log('Origin:', JSON.stringify(origin, null, 2))
console.log('Destination:', JSON.stringify(destination, null, 2))
console.log('Travel mode:', mapsTravelMode)
      const response = await fetch('/maps/route', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          origin,
          destination,
          travel_mode: mapsTravelMode,
        }),
      })

      const data = await response.json()
      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : JSON.stringify(data.detail || 'Unable to calculate route.')
        )
      }

      // Keep the route in the shape expected by the existing GoogleMap component.
      setMapsRouteEstimate({ ride_details: data.route })
      setMapsMode('explore')
      setFoodTrackingStatus('Route ready. Press Start Map to enable food discovery.')
    } catch (error) {
      setMapsRouteError(error.message || 'Unable to calculate route.')
    } finally {
      setMapsRouteLoading(false)
    }
  }

  // Start GPS tracking only after the user explicitly presses Start Map.
  const handleStartMap = () => {
    if (!mapsRouteEstimate?.ride_details) {
      setMapsRouteError('Search for a route before starting the map.')
      return
    }

    foodSessionIdRef.current = null
    setFoodRecommendations([])
    setMapsTrackingActive(true)
    setFoodTrackingStatus('Starting food discovery GPS tracking...')
  }


const detectMapsCurrentLocation = () => {
  if (!navigator.geolocation) {
    setMapsRouteError('Geolocation is not supported by this browser.')
    return
  }

  setMapsGpsLoading(true)
  setMapsRouteError('')

  navigator.geolocation.getCurrentPosition(
    async (position) => {
      try {
        const { latitude, longitude } = position.coords

        const response = await fetch(
          `/maps/reverse-geocode?latitude=${latitude}&longitude=${longitude}`
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Unable to detect current location.')
        }

        setMapsOrigin(data.location.formatted_address)
        setMapsOriginPlaceId('')
        setMapsOriginCoordinates({ latitude, longitude })
        setMapsRouteEstimate(null)
        setMapsTrackingActive(false)

      } catch (error) {
        setMapsRouteError(error.message)
      } finally {
        setMapsGpsLoading(false)
      }
    },
    (error) => {
      setMapsGpsLoading(false)

      if (error.code === error.PERMISSION_DENIED) {
        setMapsRouteError(
          'Location permission denied. Allow location access to use your current position.'
        )
      } else if (error.code === error.TIMEOUT) {
        setMapsRouteError('Location request timed out. Please try again.')
      } else {
        setMapsRouteError('Unable to retrieve your current location.')
      }
    },
    {
      enableHighAccuracy: true,
      timeout: 15000,
      maximumAge: 0
    }
  )
}


  // Start prototype journey
  const handleBookRide = () => {
    if (!rideEstimate) {
      setRideError('Please calculate your ride estimate first.')
      return
    }

    setJourneyStarted(true)
    setMapsMode('ride')
    setActiveTab('maps')
  }
  // Track GPS location during the prototype journey
useEffect(() => {
  if (!journeyStarted && !mapsTrackingActive) return

  if (!navigator.geolocation) {
    setFoodTrackingStatus('GPS is not supported by this browser.')
    return
  }

  setFoodTrackingStatus('Starting food discovery GPS tracking...')

  const watchId = navigator.geolocation.watchPosition(
    async (position) => {
      const { latitude, longitude, accuracy } = position.coords
      setCurrentGpsPosition({ lat: latitude, lng: longitude })

      if (foodRequestInProgressRef.current) return

      foodRequestInProgressRef.current = true

      try {

        const payload = {
          latitude,
          longitude,
          accuracy,
        }

        if (foodSessionIdRef.current) {
          payload.session_id = foodSessionIdRef.current
        }

        const response = await fetch('/food/track-location', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(payload),
        })

        const data = await response.json()

        if (!response.ok) {
          throw new Error(
            data.detail || 'Food tracking request failed.'
          )
        }

        foodSessionIdRef.current = data.session_id

        if (data.tracking?.search_due) {
          setFoodTrackingStatus(
            'New restaurants discovered along your journey!'
          )
        } else {
          setFoodTrackingStatus(
            'Tracking your journey for nearby restaurants...'
          )
        }

 if (
  data.tracking?.search_due &&
  Array.isArray(data.recommendations)
) {
  setFoodRecommendations(data.recommendations)
  setSelectedRestaurant(null)
}
      } catch (error) {
        console.error('Food tracking error:', error)
        setFoodTrackingStatus(error.message)
      } finally {
        foodRequestInProgressRef.current = false
      }
    },
    (error) => {
      console.error('GPS tracking error:', error)
      setFoodTrackingStatus(
        'Unable to track GPS. Please check location permission.'
      )
    },
    {
      enableHighAccuracy: true,
      maximumAge: 5000,
      timeout: 20000,
    }
  )

  return () => {
    navigator.geolocation.clearWatch(watchId)
  }
}, [journeyStarted, mapsTrackingActive])

  // Calculate acceptance percentage
  const rawProbability = Number(
    rideEstimate?.prediction?.ride_acceptance_probability ?? 0
  )

  const acceptancePercentage = Math.max(
    0,
    Math.min(100, rawProbability <= 1
      ? rawProbability * 100
      : rawProbability)
  )

  const rideDetails = rideEstimate?.ride_details
  const displayedMapRoute = mapsMode === 'ride' ? rideDetails : mapsRouteEstimate?.ride_details

  // Prepare the selected restaurant and its dishes for the details sheet.
  const selectedRestaurantName =
    selectedRestaurant?.restaurant_name ||
    selectedRestaurant?.name ||
    selectedRestaurant?.title ||
    'Nearby restaurant'

  const selectedRestaurantAddress =
    selectedRestaurant?.address ||
    selectedRestaurant?.formatted_address ||
    selectedRestaurant?.vicinity ||
    ''

  const selectedRestaurantId =
    selectedRestaurant?.restaurant_id || selectedRestaurant?.id

  const selectedRestaurantDishes = selectedRestaurant
    ? (
        selectedRestaurant.dishes ||
        selectedRestaurant.recommendations ||
        selectedRestaurant.food_items ||
        selectedRestaurant.items ||
        foodRecommendations.filter(
          (item) => item.restaurant_id === selectedRestaurantId
        )
      )
    : []

  const openDishSearch = (dishName) => {
    const searchQuery = `${dishName} ${selectedRestaurantName}`
    window.open(
      `https://www.google.com/search?q=${encodeURIComponent(searchQuery)}`,
      '_blank',
      'noopener,noreferrer'
    )
  }
  const openRecommendedDishSearch = (dish) => {
  const searchQuery =
    `${dish.suggested_food} ${dish.restaurant_name}`

  window.open(
    `https://www.google.com/search?q=${encodeURIComponent(searchQuery)}`,
    '_blank',
    'noopener,noreferrer'
  )
}

  return (
    <div className="app">

      {/* HEADER */}
      <header className="app-header">
        <div className="brand">
          <span className="brand-icon">R</span>
          <span>
            RideFlow <strong>AI</strong>
          </span>
        </div>

        {activeTab === 'maps' ? (
      <button
        className="profile-button"
        onClick={() => setActiveTab('book')}
        aria-label="Back to booking"
      >
        ←
      </button>
    ) : (
      <button className="profile-button">👤</button>
    )}
      </header>

      <main className="main-content">

        {/* BOOK RIDE */}
        {activeTab === 'book' && (
          <section>
            <p className="eyebrow">SMART RIDE BOOKING</p>

            <h1>Where are you going?</h1>

            <p className="subtitle">
              Find your ride with AI-powered acceptance predictions.
            </p>

            {/* LOCATIONS */}
            <div className="location-card">

              <LocationField
                label="Pickup location"
                value={pickup}
                onChange={handlePickupChange}
                onPlaceSelect={setPickupPlaceId}
              />

              <button
                type="button"
                className="gps-button"
                onClick={detectCurrentLocation}
                disabled={gpsLoading}
              >
                {gpsLoading
                  ? 'Getting your location...'
                  : '📍 Use current location'}
              </button>

              {gpsError && (
                <p className="gps-error">{gpsError}</p>
              )}

              <div className="location-divider" />

              <LocationField
                label="Destination"
                value={destination}
                onChange={handleDestinationChange}
                onPlaceSelect={setDestinationPlaceId}
                placeholder="Where do you want to go?"
              />

            </div>

            {/* VEHICLE SELECTION */}
            <h3>Select your vehicle</h3>

            <div className="vehicle-options">
              {['Bike', 'Auto'].map((item) => (
                <button
                  key={item}
                  className={`vehicle-card ${
                    vehicle === item ? 'selected' : ''
                  }`}
                  onClick={() => handleVehicleSelect(item)}
                >
                  <span className="vehicle-icon">
                    {item === 'Bike' ? '🏍️' : '🛺'}
                  </span>

                  <strong>{item}</strong>

                  <span className="vehicle-check">
                    {vehicle === item ? '✓ Selected' : 'Select'}
                  </span>
                </button>
              ))}
            </div>

            {/* ESTIMATE LOADING */}
            {rideLoading && (
              <div className="loading-card">
                Calculating {vehicle} fare and AI prediction...
              </div>
            )}

            {/* ERROR */}
            {rideError && (
              <p className="gps-error">{rideError}</p>
            )}

            {/* COMPACT RIDE ESTIMATE */}
            {rideEstimate && rideDetails && (
              <div className="ride-summary-card">

                <div className="ride-summary-top">
                  <div>
                    <div className="ride-fare">
                      ₹{Number(rideDetails.fare_amount).toFixed(2)}
                    </div>

                    <div className="ride-fare-label">
                      Estimated fare · {vehicle}
                    </div>
                  </div>

                  <div
                    className="acceptance-ring"
                    style={{
                      '--acceptance': acceptancePercentage,
                    }}
                  >
                    <div className="acceptance-content">
                      <strong>
                        {acceptancePercentage.toFixed(0)}%
                      </strong>
                      <small>Acceptance</small>
                    </div>
                  </div>
                </div>

                <div className="ride-route-info">
                  <div>
                    <strong>
                      {Number(rideDetails.distance_km).toFixed(2)} km
                    </strong>
                    <small>Distance</small>
                  </div>

                  <div>
                    <strong>
                      {Number(rideDetails.duration_minutes).toFixed(0)} min
                    </strong>
                    <small>Estimated time</small>
                  </div>
                </div>

                <button
                  className="book-ride-button"
                  onClick={handleBookRide}
                >
                  Book Ride
                </button>

                <p className="prediction-note">
                  AI prediction based on the existing prototype model.
                  Actual driver acceptance may vary.
                </p>

              </div>
            )}

            {!rideEstimate && !rideLoading && (
              <p className="info-text">
                Select Bike or Auto to calculate your ride estimate.
              </p>
            )}

          </section>
        )}

        {/* FUTURE RIDE */}
        {activeTab === 'future' && (
          <section>
            <p className="eyebrow">PLAN AHEAD</p>

            <h1>Future ride</h1>

            <p className="subtitle">
              Check predicted ride acceptance for your planned journey.
            </p>

            <div className="location-card">

              <LocationField
                label="Pickup location"
                value={futurePickup}
                onChange={(value) => {
                  setFuturePickup(value)
                  setFutureEstimate(null)
                  setFutureError('')
                }}
                onPlaceSelect={() => {}}
                placeholder="Enter pickup location"
              />

              <div className="location-divider" />

              <LocationField
                label="Destination"
                value={futureDestination}
              onChange={(value) => {
                setFutureDestination(value)
                setFutureEstimate(null)
                setFutureError('')
              }}
                onPlaceSelect={() => {}}
                placeholder="Enter destination"
              />

              <div className="location-divider" />

            <label>Travel date</label>
            <input
              type="date"
              value={futureDate}
              min={new Date().toLocaleDateString('en-CA')}
              max={new Date(Date.now() + 24 * 60 * 60 * 1000).toLocaleDateString('en-CA')}
              onChange={(event) => {
                setFutureDate(event.target.value)
                setFutureEstimate(null)
                setFutureError('')
              }}
            />

            <label>Travel time</label>
            <input
              type="time"
              value={futureTime}
              onChange={(event) => {
                setFutureTime(event.target.value)
                setFutureEstimate(null)
                setFutureError('')
              }}
            />

            </div>

            <h3>Select your vehicle</h3>

            <div className="vehicle-options">
              {['Bike', 'Auto'].map((item) => (
                <button
                  key={item}
                  className={`vehicle-card ${
                    futureVehicle === item ? 'selected' : ''
                  }`}
                  onClick={() => {
                    setFutureVehicle(item)
                    setFutureEstimate(null)
                    setFutureError('')
                  }}
                >
                  <span className="vehicle-icon">
                    {item === 'Bike' ? '🏍️' : '🛺'}
                  </span>

                  <strong>{item}</strong>

                  <span className="vehicle-check">
                    {futureVehicle === item ? '✓ Selected' : 'Select'}
                  </span>
                </button>
              ))}
            </div>

         <button
            className="find-ride-btn"
            onClick={handleFutureRide}
            disabled={futureLoading}
          >
            {futureLoading ? 'Calculating...' : 'Predict Future Ride'}
          </button>

          {futureError && (
            <p className="error-text">{futureError}</p>
          )}

          {futureEstimate && (() => {
            const prediction = futureEstimate.prediction || futureEstimate
            const ride = futureEstimate.ride_details || futureEstimate.ride || {}
            const alternatives = prediction.predictions || futureEstimate.predictions || []
            const originalProbability = Number(
              prediction.original_probability ??
              futureEstimate.original_probability ??
              futureEstimate.ride_acceptance_probability ??
              0
            )
            const bestPrediction =
              prediction.best_prediction ||
              futureEstimate.best_prediction ||
              [...alternatives].sort(
                (a, b) => Number(b.probability || 0) - Number(a.probability || 0)
              )[0]
            const comparisonSummary =
              prediction.comparison_summary || futureEstimate.comparison_summary
            const agentSummary =
              prediction.agent_summary ||
              futureEstimate.agent_summary ||
              prediction.final_suggestion ||
              futureEstimate.final_suggestion
            const formatTime = (value) => {
              if (!value) return 'Time unavailable'
              const date = new Date(value)
              return Number.isNaN(date.getTime())
                ? String(value)
                : date.toLocaleString('en-IN', {
                    timeZone: 'Asia/Kolkata',
                    day: 'numeric',
                    month: 'short',
                    hour: 'numeric',
                    minute: '2-digit',
                    hour12: true,
                  }) + ' IST'
            }
            const formatAiText = (value) => {
              if (typeof value !== 'string') return JSON.stringify(value)
              return value
                .replace(/\r/g, '')
                .replace(/\*\*/g, '')
                .replace(/\*/g, '')
                .replace(/^\s*[-•]\s*/gm, '')
                .replace(/\s*\n\s*/g, ' ')
                .replace(/\s{2,}/g, ' ')
                .trim()
            }
            const probabilityColor = (value) =>
              Number(value) >= 70 ? '#19a77b' : Number(value) >= 40 ? '#e6a23c' : '#dc4949'

            return (
              <div className="future-result-card">
                <div className="future-result-heading">
                  <div>
                    <p className="eyebrow">AI PREDICTION</p>
                    <h3>Future ride prediction</h3>
                  </div>
                  <span className="future-result-status">Completed</span>
                </div>

                <div className="future-original-probability">
                  <div>
                    <span>Selected time acceptance</span>
                    <strong>{originalProbability.toFixed(1)}%</strong>
                    <small>Predicted captain acceptance probability</small>
                  </div>
                  <div
                    className="future-probability-ring"
                    style={{
                      background: `conic-gradient(${probabilityColor(originalProbability)} ${Math.max(0, Math.min(100, originalProbability))}%, #e8eef5 0)`,
                    }}
                  >
                    <span>{originalProbability.toFixed(0)}%</span>
                  </div>
                </div>

                <div className="future-ride-metrics">
                  <div>
                    <small>Estimated fare</small>
                    <strong>₹{Number(ride.fare_amount ?? futureEstimate.fare_amount ?? 0).toFixed(2)}</strong>
                  </div>
                  <div>
                    <small>Distance</small>
                    <strong>{Number(ride.distance_km ?? futureEstimate.distance_km ?? 0).toFixed(2)} km</strong>
                  </div>
                  <div>
                    <small>Duration</small>
                    <strong>{Number(ride.duration_minutes ?? futureEstimate.duration_minutes ?? 0).toFixed(0)} min</strong>
                  </div>
                </div>

                {bestPrediction && (
                  <div className="future-best-time">
                    <p className="eyebrow">BEST SUGGESTED PICKUP</p>
                    <strong>{formatTime(bestPrediction.time || bestPrediction.pickup_datetime)}</strong>
                    <span>{Number(bestPrediction.probability || 0).toFixed(1)}% predicted acceptance</span>
                  </div>
                )}

                <div className="future-alternatives">
                  <h4>Alternative pickup times</h4>
                  {alternatives.length > 0 ? alternatives.map((item, index) => {
                    const probability = Math.max(0, Math.min(100, Number(item.probability || 0)))
                    return (
                      <div className="future-alternative-row" key={`${item.time || index}-${index}`}>
                        <div className="future-alternative-top">
                          <span>{formatTime(item.time || item.pickup_datetime)}</span>
                          <strong>{probability.toFixed(1)}%</strong>
                        </div>
                        <div className="future-probability-track">
                          <div
                            className="future-probability-fill"
                            style={{
                              width: `${probability}%`,
                              background: probabilityColor(probability),
                            }}
                          />
                        </div>
                      </div>
                    )
                  }) : (
                    <p className="future-result-muted">No alternative time predictions were returned.</p>
                  )}
                </div>

                {comparisonSummary && (
                  <div className="future-ai-summary">
                    <h4>Time comparison</h4>
                    <p>{formatAiText(comparisonSummary)}</p>
                  </div>
                )}

                {agentSummary && (
                  <div className="future-ai-summary">
                    <h4>AI recommendation</h4>
                    <p>{formatAiText(agentSummary)}</p>
                  </div>
                )}
              </div>
            )
          })()}
          </section>
        )}

        {/* INDEPENDENT MAPS */}
        {activeTab === 'maps' && (
          <section className="journey-screen maps-planner-screen">
            <p className="eyebrow">{mapsMode === 'ride' ? 'ACTIVE RIDE' : 'EXPLORE YOUR ROUTE'}</p>
            <h1>{mapsMode === 'ride' ? 'Your ride' : 'Maps'}</h1>
            <p className="subtitle">{mapsMode === 'ride' ? 'Your ride route and nearby food discoveries.' : 'Find a route and discover food places along the way.'}</p>

            {mapsMode === 'explore' && <div className="location-card maps-search-card">
              <LocationField
                label="From"
                value={mapsOrigin}
                onChange={(value) => {
                  setMapsOrigin(value)
                  setMapsOriginPlaceId('')
                  setMapsOriginCoordinates(null)
                  setMapsRouteEstimate(null)
                  setMapsTrackingActive(false)
                  setMapsRouteError('')
                }}
                onPlaceSelect={setMapsOriginPlaceId}
                placeholder="Choose starting point"
              />
              <button
              type="button"
              className="gps-button"
              onClick={detectMapsCurrentLocation}
              disabled={mapsGpsLoading}
            >
              {mapsGpsLoading
                ? 'Getting your location...'
                : '📍 Use current location'}
            </button>
              <div className="location-divider" />
              <LocationField
                label="To"
                value={mapsDestination}
                onChange={(value) => {
                  setMapsDestination(value)
                  setMapsDestinationPlaceId('')
                  setMapsDestinationCoordinates(null)
                  setMapsRouteEstimate(null)
                  setMapsTrackingActive(false)
                  setMapsRouteError('')
                }}
                onPlaceSelect={setMapsDestinationPlaceId}
                placeholder="Where do you want to go?"
              />
              <label className="maps-travel-mode-label">Travel mode</label>
              <div className="vehicle-options maps-travel-mode-options">
                {[
                  { value: 'TWO_WHEELER', label: 'Bike', icon: '🏍️' },
                  { value: 'WALK', label: 'Walk', icon: '🚶' },
                ].map((mode) => (
                  <button
                    type="button"
                    key={mode.value}
                    className={`vehicle-card ${mapsTravelMode === mode.value ? 'selected' : ''}`}
                    onClick={() => {
                      setMapsTravelMode(mode.value)
                      setMapsRouteEstimate(null)
                      setMapsTrackingActive(false)
                      setMapsRouteError('')
                    }}
                  >
                    <span className="vehicle-icon">{mode.icon}</span>
                    <strong>{mode.label}</strong>
                    <span className="vehicle-check">
                      {mapsTravelMode === mode.value ? '✓ Selected' : 'Select'}
                    </span>
                  </button>
                ))}
              </div>

              <button
                type="button"
                className="book-ride-button maps-search-button"
                onClick={handleMapsRouteSearch}
                disabled={mapsRouteLoading}
              >
                {mapsRouteLoading ? 'Finding route...' : 'Search Route'}
              </button>
              {mapsRouteError && <p className="gps-error">{mapsRouteError}</p>}
            </div>}

            <div className="map-container">
              {displayedMapRoute ? (
                <GoogleMap
                  rideDetails={displayedMapRoute}
                  foodRecommendations={foodRecommendations}
                  onRestaurantSelect={setSelectedRestaurant}
                  currentLocation={currentGpsPosition}
                  trackingActive={journeyStarted || mapsTrackingActive}
                  vehicleType={
                    mapsMode === 'ride'
                      ? vehicle
                      : mapsTravelMode === 'WALK'
                        ? 'Walk'
                        : 'Bike'
                  }
                />
              ) : (
                <div className="map-placeholder">
                  <span>📍</span>
                  <strong>Google Maps</strong>
                  <p>Enter your From and To locations to see the route.</p>
                </div>
              )}
            </div>

            {displayedMapRoute && mapsMode === 'explore' && (
              <div className="journey-food-card maps-route-summary">
                <div className="food-icon">🧭</div>
                <div>
                  <strong>Route found · {mapsTravelMode === 'WALK' ? 'Walk' : 'Bike'}</strong>
                  <p>{mapsOrigin} → {mapsDestination}</p>
                  <small>
                    {Number(displayedMapRoute.distance_km).toFixed(2)} km · {
                      Number(displayedMapRoute.duration_minutes).toFixed(0)
                    } min
                  </small>
                  <button
                    type="button"
                    className="book-ride-button maps-search-button"
                    onClick={handleStartMap}
                    disabled={mapsTrackingActive}
                  >
                    {mapsTrackingActive ? 'Map Started' : 'Start Map'}
                  </button>
                </div>
              </div>
            )}

            <div className="journey-food-card">
              <div className="food-icon">🍽️</div>

              <div style={{ flex: 1 }}>
                <strong>Discover food nearby</strong>
                <p>{journeyStarted || mapsTrackingActive ? foodTrackingStatus : 'Press Start Map after route preview to enable food discovery.'}</p>
                <small>{foodRecommendations.length} food recommendations received</small>
              </div>

              <button
                type="button"
                onClick={() => setShowFoodCart(true)}
                disabled={foodRecommendations.length === 0}
                aria-label={`Open ${foodRecommendations.length} food recommendations`}
                style={{
                  flex: '0 0 auto',
                  border: 0,
                  borderRadius: 12,
                  padding: '10px 14px',
                  background: '#2878f0',
                  color: '#ffffff',
                  fontSize: 14,
                  fontWeight: 700,
                  cursor: foodRecommendations.length === 0 ? 'not-allowed' : 'pointer',
                  opacity: foodRecommendations.length === 0 ? 0.5 : 1,
                }}
              >
                🛒 {foodRecommendations.length}
              </button>
            </div>
          </section>
        )}

    {/* FOOD RECOMMENDATIONS CART */}
    {showFoodCart && (
      <div
        role="presentation"
        onClick={() => setShowFoodCart(false)}
        style={{
          position: 'fixed',
          inset: 0,
          zIndex: 1100,
          background: 'rgba(8, 20, 40, 0.62)',
          backdropFilter: 'blur(5px)',
          WebkitBackdropFilter: 'blur(5px)',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'flex-end',
          paddingTop: 24,
        }}
      >
        <section
          role="dialog"
          aria-modal="true"
          aria-labelledby="food-cart-title"
          onClick={(event) => event.stopPropagation()}
          style={{
            width: '100%',
            maxWidth: 520,
            maxHeight: '88vh',
            overflowY: 'auto',
            padding: '12px 20px 28px',
            borderRadius: '28px 28px 0 0',
            background: '#f7f9fc',
            boxSizing: 'border-box',
            boxShadow: '0 -12px 40px rgba(8, 20, 40, 0.18)',
            animation: 'foodSheetEnter 220ms ease-out',
          }}
        >
          <div
            style={{
              width: 42,
              height: 5,
              borderRadius: 99,
              background: '#cbd5e1',
              margin: '0 auto 18px',
            }}
          />

          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 12,
              marginBottom: 6,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 11 }}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 14,
                  display: 'grid',
                  placeItems: 'center',
                  background: '#e8f0ff',
                  fontSize: 23,
                }}
              >
                🍽️
              </div>
              <div>
                <h2
                  id="food-cart-title"
                  style={{
                    margin: 0,
                    color: '#142b4a',
                    fontSize: 21,
                    lineHeight: 1.2,
                    fontWeight: 800,
                  }}
                >
                  Food Recommendations
                </h2>
                <p style={{ margin: '4px 0 0', color: '#71839c', fontSize: 13 }}>
                  Pick something delicious nearby
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setShowFoodCart(false)}
              aria-label="Close food recommendations"
              style={{
                width: 38,
                height: 38,
                border: '1px solid #e2e8f0',
                borderRadius: 12,
                background: '#ffffff',
                color: '#334155',
                fontSize: 22,
                lineHeight: 1,
                cursor: 'pointer',
              }}
            >
              ×
            </button>
          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              margin: '18px 0 13px',
            }}
          >
            <span style={{ color: '#64748b', fontSize: 13 }}>
              Food Agent shortlist
            </span>
            <span
              style={{
                padding: '6px 11px',
                borderRadius: 99,
                background: '#e8f0ff',
                color: '#245fc2',
                fontSize: 12,
                fontWeight: 800,
              }}
            >
              {foodRecommendations.length} dishes
            </span>
          </div>

          {foodRecommendations.length > 0 ? (
            <div style={{ display: 'grid', gap: 12 }}>
              {foodRecommendations.map((dish, index) => (
                <article
                  key={`${dish.restaurant_id}-${dish.suggested_food}-${index}`}
                  style={{
                    position: 'relative',
                    padding: '16px',
                    border: '1px solid #e5ebf3',
                    borderRadius: 18,
                    background: '#ffffff',
                    boxShadow: '0 4px 14px rgba(28, 55, 90, 0.045)',
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'flex-start',
                      justifyContent: 'space-between',
                      gap: 10,
                    }}
                  >
                    <div style={{ minWidth: 0 }}>
                      <div
                        style={{
                          color: '#142b4a',
                          fontSize: 16,
                          lineHeight: 1.35,
                          fontWeight: 800,
                        }}
                      >
                        {dish.suggested_food}
                      </div>
                      <p
                        style={{
                          margin: '5px 0 0',
                          color: '#64748b',
                          fontSize: 13,
                          lineHeight: 1.4,
                        }}
                      >
                        {dish.restaurant_name}
                      </p>
                    </div>
                    <span
                      style={{
                        flex: '0 0 auto',
                        padding: '5px 8px',
                        borderRadius: 8,
                        background: '#f1f5f9',
                        color: '#52647b',
                        fontSize: 10,
                        fontWeight: 800,
                        textTransform: 'uppercase',
                        letterSpacing: 0.35,
                      }}
                    >
                      #{index + 1}
                    </span>
                  </div>

                  <div
                    style={{
                      display: 'flex',
                      flexWrap: 'wrap',
                      alignItems: 'center',
                      gap: 8,
                      marginTop: 12,
                    }}
                  >
                    <span
                      style={{
                        padding: '6px 9px',
                        borderRadius: 8,
                        background: '#f0fdf4',
                        color: '#15803d',
                        fontSize: 12,
                        fontWeight: 700,
                      }}
                    >
                      {dish.price != null ? `₹${dish.price}` : 'Price unavailable'}
                    </span>
                    {dish.recommendation_type && (
                      <span
                        style={{
                          padding: '6px 9px',
                          borderRadius: 8,
                          background: '#fff7ed',
                          color: '#b45309',
                          fontSize: 11,
                          fontWeight: 700,
                        }}
                      >
                        {dish.recommendation_type}
                      </span>
                    )}
                  </div>

                  {dish.review_evidence && (
                    <div
                      style={{
                        display: 'flex',
                        gap: 8,
                        marginTop: 12,
                        padding: '10px 11px',
                        borderRadius: 11,
                        background: '#f5f8ff',
                        color: '#64748b',
                        fontSize: 12,
                        lineHeight: 1.5,
                      }}
                    >
                      <span aria-hidden="true">💬</span>
                      <span>{dish.review_evidence}</span>
                    </div>
                  )}

                  <button
                    type="button"
                    onClick={() => openRecommendedDishSearch(dish)}
                    style={{
                      width: '100%',
                      marginTop: 14,
                      padding: '11px 14px',
                      border: 0,
                      borderRadius: 11,
                      background: 'linear-gradient(135deg, #347ff2, #2164d5)',
                      color: '#ffffff',
                      fontSize: 14,
                      fontWeight: 750,
                      cursor: 'pointer',
                      boxShadow: '0 4px 10px rgba(40, 120, 240, 0.2)',
                    }}
                  >
                    Search this dish ↗
                  </button>
                </article>
              ))}
            </div>
          ) : (
            <div
              style={{
                padding: '30px 18px',
                borderRadius: 16,
                background: '#ffffff',
                textAlign: 'center',
                color: '#64748b',
              }}
            >
              <div style={{ fontSize: 30, marginBottom: 8 }}>🍲</div>
              <strong style={{ color: '#142b4a' }}>No recommendations yet</strong>
              <p style={{ margin: '6px 0 0', fontSize: 13 }}>
                Start your map to discover food along your route.
              </p>
            </div>
          )}

          <p
            style={{
              margin: '16px 0 0',
              color: '#94a3b8',
              fontSize: 11,
              lineHeight: 1.5,
              textAlign: 'center',
            }}
          >
            Recommendations are for discovery only. Search to view current menus and details.
          </p>
        </section>
      </div>
    )}
    {/* RESTAURANT DETAILS BOTTOM SHEET */}
    {selectedRestaurant && (
      <div
        role="presentation"
        onClick={() => setSelectedRestaurant(null)}
        style={{
          position: 'fixed',
          inset: 0,
          zIndex: 1000,
          display: 'flex',
          alignItems: 'flex-end',
          justifyContent: 'center',
          background: 'rgba(10, 25, 50, 0.42)',
          backdropFilter: 'blur(3px)',
        }}
      >
        <section
          role="dialog"
          aria-modal="true"
          aria-labelledby="restaurant-sheet-title"
          onClick={(event) => event.stopPropagation()}
          style={{
            width: '100%',
            maxWidth: 430,
            maxHeight: '78vh',
            overflowY: 'auto',
            boxSizing: 'border-box',
            padding: '12px 22px 28px',
            borderRadius: '26px 26px 0 0',
            background: '#ffffff',
            boxShadow: '0 -12px 40px rgba(20, 45, 85, 0.18)',
            color: '#102a50',
          }}
        >
          <div
            style={{
              width: 42,
              height: 5,
              margin: '0 auto 18px',
              borderRadius: 99,
              background: '#dbe5f2',
            }}
          />

          <div
            style={{
              display: 'flex',
              alignItems: 'flex-start',
              justifyContent: 'space-between',
              gap: 12,
            }}
          >
            <div>
              <p
                style={{
                  margin: '0 0 6px',
                  color: '#2878f0',
                  fontSize: 11,
                  fontWeight: 800,
                  letterSpacing: '1.2px',
                }}
              >
                NEARBY RESTAURANT
              </p>
              <h2
                id="restaurant-sheet-title"
                style={{
                  margin: 0,
                  fontSize: 21,
                  lineHeight: 1.25,
                  fontWeight: 800,
                }}
              >
                {selectedRestaurantName}
              </h2>
            </div>

            <button
              type="button"
              onClick={() => setSelectedRestaurant(null)}
              aria-label="Close restaurant details"
              style={{
                flex: '0 0 36px',
                width: 36,
                height: 36,
                border: 0,
                borderRadius: '50%',
                background: '#eef4fc',
                color: '#29466b',
                fontSize: 23,
                lineHeight: 1,
                cursor: 'pointer',
              }}
            >
              ×
            </button>
          </div>

          {selectedRestaurantAddress && (
            <p
              style={{
                margin: '9px 0 20px',
                color: '#71839c',
                fontSize: 13,
                lineHeight: 1.5,
              }}
            >
              📍 {selectedRestaurantAddress}
            </p>
          )}

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              margin: '18px 0 12px',
            }}
          >
            <h3 style={{ margin: 0, fontSize: 16, fontWeight: 800 }}>
              Recommended dishes
            </h3>
            <span style={{ color: '#8192aa', fontSize: 12 }}>
              {Array.isArray(selectedRestaurantDishes)
                ? selectedRestaurantDishes.length
                : 0} items
            </span>
          </div>

          {Array.isArray(selectedRestaurantDishes) &&
          selectedRestaurantDishes.length > 0 ? (
            <div style={{ display: 'grid', gap: 10 }}>
              {selectedRestaurantDishes.map((dish, index) => {
                const dishName =
                  typeof dish === 'string'
                    ? dish
                    : dish.suggested_food ||
                      dish.food_name ||
                      dish.name ||
                      dish.title ||
                      'Recommended dish'

                return (
                  <div
                    key={`${dishName}-${index}`}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: 12,
                      padding: '13px 14px',
                      border: '1px solid #e5edf7',
                      borderRadius: 15,
                      background: '#f8fbff',
                    }}
                  >
                    <div style={{ minWidth: 0 }}>
                      <strong
                        style={{
                          display: 'block',
                          fontSize: 14,
                          lineHeight: 1.35,
                          color: '#18365d',
                        }}
                      >
                        🍽️ {dishName}
                      </strong>
                      {dish?.description && (
                        <small
                          style={{
                            display: 'block',
                            marginTop: 4,
                            color: '#8192aa',
                          }}
                        >
                          {dish.description}
                        </small>
                      )}
                    </div>

                    <button
                      type="button"
                      onClick={() => openDishSearch(dishName)}
                      style={{
                        flex: '0 0 auto',
                        border: 0,
                        borderRadius: 10,
                        padding: '9px 11px',
                        background: '#2878f0',
                        color: '#ffffff',
                        fontSize: 12,
                        fontWeight: 700,
                        cursor: 'pointer',
                      }}
                    >
                      Search ↗
                    </button>
                  </div>
                )
              })}
            </div>
          ) : (
            <p
              style={{
                margin: '8px 0 4px',
                padding: 15,
                borderRadius: 14,
                background: '#f5f8fc',
                color: '#71839c',
                fontSize: 13,
                lineHeight: 1.5,
              }}
            >
              No dish recommendations are available for this restaurant yet.
            </p>
          )}
        </section>
      </div>
    )}

      </main>

      {/* BOTTOM NAVIGATION */}
      <nav className="bottom-nav">
        <button
          className={activeTab === 'book' ? 'active' : ''}
          onClick={() => setActiveTab('book')}
        >
          <span>🏍️</span>
          <small>Book Ride</small>
        </button>

        <button
          className={activeTab === 'future' ? 'active' : ''}
          onClick={() => setActiveTab('future')}
        >
          <span>📅</span>
          <small>Future Ride</small>
        </button>

        <button
          className={activeTab === 'maps' ? 'active' : ''}
          onClick={() => { setMapsMode('explore'); setActiveTab('maps') }}
        >
          <span>🗺️</span>
          <small>Maps</small>
        </button>
      </nav>

    </div>
  )
}

export default App
