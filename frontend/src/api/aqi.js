import api from './axios'

/**
 * AQI API Service
 * Handles all communication with the FastAPI backend
 */

export const aqiAPI = {
  /**
   * Fetch current AQI data for a location
   */
  async getCurrentAQI(locationId) {
    const response = await api.get(`/api/v1/aqi/current`, {
      params: { location_id: locationId }
    })
    return response.data
  },

  /**
   * Fetch all monitored locations
   */
  async getLocations() {
    const response = await api.get(`/api/v1/aqi/locations`)
    return response.data
  },

  /**
   * Fetch AQI dynamically by coordinates
   */
  async getAQIByCoords(lat, lon) {
    const response = await api.get('/api/v1/aqi/by-coordinates', {
      params: { lat, lon }
    })
    return response.data
  },

  /**
   * Fetch AQI dynamically by city
   */
  async getAQIByCity(city, state, country) {
    const response = await api.get('/api/v1/aqi/by-city', {
      params: { city, state, country }
    })
    return response.data
  },

  /**
   * Fetch historical AQI data
   */
  async getHistoricalAQI(locationId, startDate, endDate) {
    const response = await api.get(`/api/v1/aqi/historical`, {
      params: {
        location_id: locationId,
        start_date: startDate,
        end_date: endDate,
      }
    })
    return response.data
  },

  /**
   * Get AQI prediction
   */
  async getPrediction(locationId, hoursAhead = 6) {
    const response = await api.get(`/api/v1/aqi/prediction`, {
      params: {
        location_id: locationId,
        hours_ahead: hoursAhead,
      }
    })
    return response.data
  },

  /**
   * Get AQI statistics
   */
  async getStats(locationId, period = '24h') {
    const response = await api.get(`/api/v1/aqi/stats`, {
      params: {
        location_id: locationId,
        period,
      }
    })
    return response.data
  },

  /**
   * Get health risk assessment
   */
  async getHealthRisk(aqiValue) {
    const response = await api.get(`/api/v1/aqi/health-risk`, {
      params: { aqi_value: aqiValue }
    })
    return response.data
  },

  /**
   * Trigger AQI data refresh
   */
  async refreshData(locationIds = null) {
    const params = locationIds ? { location_ids: locationIds } : {}
    const response = await api.post('/api/v1/aqi/refresh', null, { params })
    return response.data
  },

  /**
   * Health check
   */
  async healthCheck() {
    const response = await api.get('/health')
    return response.data
  },
}

export default aqiAPI
