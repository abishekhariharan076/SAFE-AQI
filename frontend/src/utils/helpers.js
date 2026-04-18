/**
 * Utility helper functions for the frontend
 */

/**
 * Get AQI category from numeric value
 */
export const getAQICategory = (aqiValue) => {
  if (aqiValue <= 50) return 'Good'
  if (aqiValue <= 100) return 'Moderate'
  if (aqiValue <= 150) return 'Unhealthy for Sensitive Groups'
  if (aqiValue <= 200) return 'Unhealthy'
  if (aqiValue <= 300) return 'Very Unhealthy'
  return 'Hazardous'
}

/**
 * Get AQI color for display
 */
export const getAQIColor = (aqiValue) => {
  if (aqiValue <= 50) return '#00E400'
  if (aqiValue <= 100) return '#FFFF00'
  if (aqiValue <= 150) return '#FF7E00'
  if (aqiValue <= 200) return '#FF0000'
  if (aqiValue <= 300) return '#8F3F97'
  return '#7E0023'
}

/**
 * Get AQI emoji for visual indication
 */
export const getAQIEmoji = (aqiValue) => {
  if (aqiValue <= 50) return '😊'
  if (aqiValue <= 100) return '😐'
  if (aqiValue <= 150) return '😷'
  if (aqiValue <= 200) return '😰'
  if (aqiValue <= 300) return '😱'
  return '🚨'
}

/**
 * Get AQI tailwind color class
 */
export const getAQIClass = (aqiValue) => {
  if (aqiValue <= 50) return 'aqi-good'
  if (aqiValue <= 100) return 'aqi-moderate'
  if (aqiValue <= 150) return 'aqi-usg'
  if (aqiValue <= 200) return 'aqi-unhealthy'
  if (aqiValue <= 300) return 'aqi-very-unhealthy'
  return 'aqi-hazardous'
}

/**
 * Format date for display
 */
export const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}

/**
 * Format time ago
 */
export const timeAgo = (dateString) => {
  const date = new Date(dateString)
  const now = new Date()
  const seconds = Math.floor((now - date) / 1000)

  if (seconds < 60) return 'Just now'
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
  return `${Math.floor(seconds / 86400)}d ago`
}

/**
 * Get filtration level recommendation
 */
export const getFiltrationLevel = (aqiValue) => {
  if (aqiValue <= 50) return { level: 'Off', icon: '⭕', color: 'text-gray-500' }
  if (aqiValue <= 100) return { level: 'Low', icon: '🌱', color: 'text-green-500' }
  if (aqiValue <= 150) return { level: 'Medium', icon: '💨', color: 'text-yellow-500' }
  if (aqiValue <= 200) return { level: 'High', icon: '💨💨', color: 'text-orange-500' }
  return { level: 'Maximum', icon: '🚨💨', color: 'text-red-500' }
}

/**
 * Calculate trend direction
 */
export const getTrend = (values) => {
  if (!values || values.length < 2) return 'Stable'

  const slope = values[values.length - 1] - values[0]
  if (slope > 10) return 'Increasing'
  if (slope < -10) return 'Decreasing'
  return 'Stable'
}

/**
 * Get trend icon
 */
export const getTrendIcon = (trend) => {
  switch (trend) {
    case 'Increasing': return '📈'
    case 'Decreasing': return '📉'
    default: return '➡️'
  }
}
