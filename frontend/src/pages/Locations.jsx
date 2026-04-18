import { useState, useEffect } from 'react'
import { MapPin, Droplets, TrendingUp, AlertTriangle } from 'lucide-react'
import { StatCard, LoadingSpinner } from '../components'
import aqiAPI from '../api/aqi'

const SAMPLE_LOCATIONS = [
  {
    location_id: 'demo-london',
    location_name: 'London',
    aqi_value: 39,
    aqi_category: 'Good',
    pm25: 12.1,
    pm10: 21.3,
    last_updated: new Date().toISOString(),
  },
  {
    location_id: 'demo-sathy-1',
    location_name: 'Sathyamangalam',
    aqi_value: 69,
    aqi_category: 'Moderate',
    pm25: 35.2,
    pm10: 48.4,
    last_updated: new Date().toISOString(),
  },
  {
    location_id: 'demo-sathy-2',
    location_name: 'Coimbatore Region',
    aqi_value: 82,
    aqi_category: 'Moderate',
    pm25: 41.8,
    pm10: 56.2,
    last_updated: new Date().toISOString(),
  },
]

export default function Locations() {
  const [loading, setLoading] = useState(true)
  const [locations, setLocations] = useState([])
  const [selectedLocation, setSelectedLocation] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchLocations = async () => {
      try {
        setLoading(true)
        const data = await aqiAPI.getLocations()
        setLocations(data || [])
        setError(null)
      } catch (err) {
        console.error('Failed to fetch locations:', err)
        setLocations(SAMPLE_LOCATIONS)
        setError(err?.response?.data?.detail || 'Backend unavailable. Showing demo locations.')
      } finally {
        setLoading(false)
      }
    }

    fetchLocations()
  }, [])

  const getAQIColor = (aqi) => {
    if (aqi <= 50) return 'bg-green-500'
    if (aqi <= 100) return 'bg-yellow-500'
    if (aqi <= 150) return 'bg-orange-500'
    if (aqi <= 200) return 'bg-red-500'
    if (aqi <= 300) return 'bg-purple-500'
    return 'bg-red-900'
  }

  // Use the API's aqi_category if available, otherwise fallback
  const getAQIStatus = (category, aqi) => {
    if (category) return category
    if (aqi <= 50) return 'Good'
    if (aqi <= 100) return 'Moderate'
    if (aqi <= 150) return 'USG'
    if (aqi <= 200) return 'Unhealthy'
    if (aqi <= 300) return 'Very Unhealthy'
    return 'Hazardous'
  }

  if (loading) {
    return <LoadingSpinner text="Loading locations..." />
  }

  const avgAqi = locations.length > 0 
    ? Math.round(locations.reduce((sum, loc) => sum + loc.aqi_value, 0) / locations.length) 
    : 0

  const activeAlerts = locations.filter(loc => loc.aqi_value > 150).length

  return (
    <div className="space-y-6">
      {error && (
        <div className="bg-white border-2 border-black p-4 text-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
          <p className="font-semibold uppercase text-xl border-b-2 border-black inline-block mb-2">Demo Mode</p>
          <p className="font-medium">{error}</p>
        </div>
      )}

      {/* Header Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Locations"
          value={locations.length}
          icon={MapPin}
          color="blue"
        />
        <StatCard
          title="Monitored"
          value={locations.length}
          icon={MapPin}
          color="green"
        />
        <StatCard
          title="Avg AQI"
          value={avgAqi}
          icon={TrendingUp}
          color="yellow"
        />
        <StatCard
          title="Active Alerts"
          value={activeAlerts}
          icon={AlertTriangle}
          color="red"
        />
      </div>

      {/* Locations Grid */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {locations.map((location) => {
          const aqi = location.aqi_value || 0
          const status = getAQIStatus(location.aqi_category, aqi)
          const color = getAQIColor(aqi)

          return (
            <div
              key={location.location_id}
              onClick={() => setSelectedLocation(location)}
              className={`card cursor-pointer transition-all hover:scale-105 ${
                selectedLocation?.location_id === location.location_id ? 'ring-2 ring-blue-500' : ''
              }`}
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className={`w-3 h-3 rounded-full ${color} animate-pulse`} />
                  <div>
                    <h3 className="font-semibold text-gray-800 break-words max-w-[150px] truncate" title={location.location_name}>
                      {location.location_name}
                    </h3>
                    <p className="text-sm text-gray-500 truncate max-w-[150px]" title={location.location_id}>
                      ID: {location.location_id}
                    </p>
                  </div>
                </div>
                <span className={`px-2 py-1 rounded text-xs font-semibold ${color} text-white whitespace-nowrap`}>
                  {status}
                </span>
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <div className="text-3xl font-medium text-gray-800">{aqi}</div>
                  <div className="text-sm text-gray-500">AQI</div>
                </div>
                <div className="text-right text-sm text-gray-500">
                  <div>Region: Unknown</div>
                  <div>Updated {new Date(location.last_updated).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</div>
                </div>
              </div>

              <div className="mt-4 pt-4 border-t">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500">Monitoring Status</span>
                  <span className="text-green-600 font-medium">Active</span>
                </div>
              </div>
            </div>
          )
        })}
        {locations.length === 0 && (
          <div className="col-span-full bg-white p-8 rounded-xl shadow-sm border border-gray-100 text-center text-gray-500">
            No locations are currently being monitored. Check back when data is added!
          </div>
        )}
      </div>

      {/* Location Detail Modal */}
      {selectedLocation && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-semibold text-gray-800">
                {selectedLocation.location_name}
              </h3>
              <button
                onClick={() => setSelectedLocation(null)}
                className="text-gray-400 hover:text-gray-600"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="text-sm text-gray-500">Location ID</label>
                <p className="font-medium break-all">{selectedLocation.location_id}</p>
              </div>
              <div>
                <label className="text-sm text-gray-500">Latest Update</label>
                <p className="font-medium">
                  {new Date(selectedLocation.last_updated).toLocaleString()}
                </p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm text-gray-500">PM2.5</label>
                  <p className="font-medium">{selectedLocation.pm25 ? `${selectedLocation.pm25} µg/m³` : 'N/A'}</p>
                </div>
                <div>
                  <label className="text-sm text-gray-500">PM10</label>
                  <p className="font-medium">{selectedLocation.pm10 ? `${selectedLocation.pm10} µg/m³` : 'N/A'}</p>
                </div>
              </div>
              <div>
                <label className="text-sm text-gray-500">Current AQI</label>
                <p className="font-medium">
                  {selectedLocation.aqi_value} ({selectedLocation.aqi_category})
                </p>
              </div>
            </div>

            <div className="mt-6 flex gap-3">
              <button
                onClick={() => setSelectedLocation(null)}
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
              >
                Close
              </button>
              <button 
                onClick={() => setSelectedLocation(null)}
                className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Dashboard
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
