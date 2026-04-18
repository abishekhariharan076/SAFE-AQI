import { useState, useEffect } from 'react'
import { Droplets, Wind, TrendingUp, Activity } from 'lucide-react'
import { aqiAPI } from '../api/aqi'
import { AQICard, HealthRiskCard, StatCard, LoadingSpinner, LocationPromptModal } from '../components'
import AQITrendChart from '../components/AQITrendChart'

// Sample locations for demonstration
const SAMPLE_LOCATIONS = [
  { id: 'loc_001', name: 'Rural District A' },
  { id: 'loc_002', name: 'Small Town B' },
  { id: 'loc_003', name: 'Village C' },
]

export default function Dashboard() {
  const [loading, setLoading] = useState(true)
  const [currentAQI, setCurrentAQI] = useState(null)
  const [healthRisk, setHealthRisk] = useState(null)
  const [stats, setStats] = useState(null)
  const [chartData, setChartData] = useState({ hours: [], values: [] })
  const [selectedLocation, setSelectedLocation] = useState(SAMPLE_LOCATIONS[0])
  const [error, setError] = useState(null)

  const [showModal, setShowModal] = useState(false)
  const [userLocationStr, setUserLocationStr] = useState(null)

  useEffect(() => {
    const stored = localStorage.getItem('userLocation')
    if (!stored) {
      setShowModal(true)
    } else {
      setUserLocationStr(stored)
    }
  }, [])

  useEffect(() => {
    if (userLocationStr) {
      fetchDashboardData()
    }
  }, [userLocationStr])

  const handleLocationAcquired = (data) => {
    const locStr = JSON.stringify(data)
    localStorage.setItem('userLocation', locStr)
    setUserLocationStr(locStr)
    setShowModal(false)
  }

  const handleCloseModal = () => {
    setShowModal(false)
    if (!userLocationStr) {
      setLoading(false)
      setSampleData()
    }
  }

  // Update background when AQI is low or moderate
  useEffect(() => {
    if (currentAQI && currentAQI.aqi_value <= 100) {
      document.body.style.backgroundColor = '#E5F0F9'
    } else {
      document.body.style.backgroundColor = '#ffffff'
    }

    return () => {
      document.body.style.backgroundColor = '#ffffff'
    }
  }, [currentAQI])

  const fetchDashboardData = async () => {
    setLoading(true)
    setError(null)

    try {
      let aqiData;
      const parsedLoc = JSON.parse(userLocationStr);
      
      // Immediately set selected location name for better UX
      if (parsedLoc.type === 'city') {
        setSelectedLocation({ id: 'pending', name: `${parsedLoc.city}, ${parsedLoc.state}` });
      } else {
        setSelectedLocation({
          id: parsedLoc.location_id || 'pending',
          name: parsedLoc.name || 'Detecting nearby location...',
        });
      }

      if (parsedLoc.type === 'coords') {
        aqiData = await aqiAPI.getAQIByCoords(parsedLoc.lat, parsedLoc.lon)
      } else {
        aqiData = await aqiAPI.getAQIByCity(parsedLoc.city, parsedLoc.state, parsedLoc.country)
      }
      
      setCurrentAQI(aqiData)
      setSelectedLocation({ id: aqiData.location_id, name: aqiData.location_name })
      if (parsedLoc.type === 'coords') {
        localStorage.setItem('userLocation', JSON.stringify({
          ...parsedLoc,
          name: aqiData.location_name,
          location_id: aqiData.location_id,
        }))
      }

      // Fetch health risk assessment
      const riskData = await aqiAPI.getHealthRisk(aqiData.aqi_value)
      setHealthRisk(riskData)

      // Fetch statistics
      const statsData = await aqiAPI.getStats(aqiData.location_id, '24h')
      setStats(statsData)

      // Generate sample chart data (will be replaced with real data in Phase 2)
      setChartData(generateSampleChartData())

    } catch (err) {
      console.error('Error fetching dashboard data:', err)
      setError(err?.response?.data?.detail || 'Unable to fetch real-time air quality data.')
      // Set sample data for demonstration
      setSampleData()
    } finally {
      setLoading(false)
    }
  }

  const generateSampleChartData = () => {
    // Generate 24 hours of sample data
    const hours = []
    const values = []
    const now = new Date()

    for (let i = 23; i >= 0; i--) {
      const time = new Date(now.getTime() - i * 60 * 60 * 1000)
      hours.push(time.toLocaleTimeString('en-US', { hour: 'numeric' }))
      // Simulate realistic AQI variation
      values.push(Math.floor(40 + Math.random() * 60 + Math.sin(i / 3) * 20))
    }

    return { hours, values }
  }

  const setSampleData = () => {
    // Sample data for demonstration when API is not available
    setCurrentAQI({
      location_id: selectedLocation.id,
      location_name: selectedLocation.name,
      aqi_value: 85,
      aqi_category: 'Moderate',
      pm25: 35.2,
      pm10: 68.5,
      timestamp: new Date().toISOString(),
    })
    setHealthRisk({
      risk_level: 'Moderate',
      general_population: 'Air quality is acceptable for most people.',
      sensitive_groups: 'Unusually sensitive individuals may experience symptoms.',
      recommended_actions: ['Consider reducing prolonged outdoor exertion if sensitive'],
    })
    setStats({
      avg_aqi: 78,
      min_aqi: 45,
      max_aqi: 112,
      avg_pm25: 32.5,
      avg_pm10: 58.3,
      unhealthy_hours: 3,
    })
    setChartData(generateSampleChartData())
  }

  if (loading && showModal === false) {
    return <LoadingSpinner text="Fetching air quality data..." />
  }

  return (
    <div className="space-y-6 max-w-6xl mx-auto p-4 md:p-8">
      <div className="border-b-2 border-black pb-4 mb-8">
        <h1 className="text-4xl font-semibold uppercase tracking-tight text-black">Air Quality Monitor</h1>
      </div>
      {showModal && <LocationPromptModal onLocationAcquired={handleLocationAcquired} onClose={handleCloseModal} />}
      
      {/* Location Selector */}
      <div className="flex flex-col md:flex-row md:items-center gap-4 bg-white border-2 border-black p-4 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
        <label className="text-black font-medium uppercase tracking-wider">Monitoring Location:</label>
        <div className="flex-1 text-black font-medium flex items-center justify-between">
            <span className="text-xl">{selectedLocation?.name || 'Loading...'}</span>
            <button onClick={() => setShowModal(true)} className="ml-4 px-4 py-2 border-2 border-black text-black hover:bg-black hover:text-white uppercase font-medium text-xs transition-colors">Change Location</button>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-white border-2 border-black p-4 text-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]">
          <p className="font-semibold uppercase text-xl border-b-2 border-black inline-block mb-2">Demo Mode</p>
          <p className="font-medium">{error}</p>
        </div>
      )}

      {/* Stats Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Current AQI"
          value={currentAQI?.aqi_value || '--'}
          trend={chartData.values.length > 1 ?
            (chartData.values[chartData.values.length - 1] > chartData.values[0] ? '+Increasing' : '-Decreasing')
            : 'Stable'}
          icon={Activity}
          color="black"
        />
        <StatCard
          title="Avg PM2.5"
          value={stats?.avg_pm25?.toFixed(1) || '--'}
          unit="μg/m³"
          icon={Droplets}
          color="black"
        />
        <StatCard
          title="Avg PM10"
          value={stats?.avg_pm10?.toFixed(1) || '--'}
          unit="μg/m³"
          icon={Wind}
          color="black"
        />
        <StatCard
          title="Unhealthy Hours"
          value={stats?.unhealthy_hours || '--'}
          trend="last 24h"
          icon={TrendingUp}
          color="black"
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* AQI Card */}
        <div className="lg:col-span-1">
          {currentAQI && (
            <AQICard
              data={currentAQI}
              locationName={selectedLocation.name}
            />
          )}
        </div>

        {/* Health Risk */}
        <div className="lg:col-span-1">
          {healthRisk && (
            <HealthRiskCard
              aqiValue={currentAQI?.aqi_value || 0}
              riskData={healthRisk}
            />
          )}
        </div>

        {/* AQI Trend Chart */}
        <div className="lg:col-span-1 card">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">24-Hour AQI Trend</h3>
          <AQITrendChart data={chartData} />
        </div>
      </div>
    </div>
  )
}
