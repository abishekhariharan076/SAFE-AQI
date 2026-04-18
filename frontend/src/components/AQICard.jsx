import { Droplets, Wind } from 'lucide-react'
import { getAQIClass, getAQIEmoji, getFiltrationLevel, timeAgo } from '../utils/helpers'

export default function AQICard({ data, locationName }) {
  const {
    aqi_value,
    aqi_category,
    pm25,
    pm10,
    timestamp,
    primary_pollutant,
  } = data

  const aqiClass = getAQIClass(aqi_value)
  const emoji = getAQIEmoji(aqi_value)
  const filtration = getFiltrationLevel(aqi_value)

  return (
    <div className="card">
      <div className="flex items-start justify-between mb-6 border-b-2 border-black pb-4">
        <div>
          <h3 className="text-black text-lg font-semibold uppercase">{locationName}</h3>
          <p className="text-black font-medium text-xs">UPDATED: {timeAgo(timestamp)}</p>
        </div>
        <div className="text-right">
          <div className="text-xs font-medium text-black uppercase mb-1">Status</div>
          <span className="px-3 py-1 border-2 border-black text-black text-xs font-semibold uppercase isolate bg-white group-hover:bg-black group-hover:text-white transition-colors">
            {aqi_category}
          </span>
        </div>
      </div>

      {/* Main AQI Display */}
      <div className="flex items-center gap-6 mb-8">
        <div>
          <div className="text-7xl font-semibold text-black tracking-tighter leading-none">{aqi_value}</div>
          <div className="text-black font-medium uppercase tracking-widest mt-1">AQI INDEX</div>
        </div>
      </div>

      {/* Pollutants */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        {pm25 !== null && pm25 !== undefined && (
          <div className="bg-white border-2 border-black p-3 shadow-[2px_2px_0_0_rgba(0,0,0,1)] hover:bg-black hover:text-white group transition-colors">
            <div className="flex items-center gap-2 font-medium uppercase text-xs mb-1 group-hover:text-white">
              <Droplets className="w-4 h-4" />
              PM2.5
            </div>
            <div className="text-xl font-semibold group-hover:text-white">
              {pm25.toFixed(1)}
              <span className="text-xs font-medium ml-1">μg/m³</span>
            </div>
          </div>
        )}

        {pm10 !== null && pm10 !== undefined && (
          <div className="bg-white border-2 border-black p-3 shadow-[2px_2px_0_0_rgba(0,0,0,1)] hover:bg-black hover:text-white group transition-colors">
            <div className="flex items-center gap-2 font-medium uppercase text-xs mb-1 group-hover:text-white">
              <Wind className="w-4 h-4" />
              PM10
            </div>
            <div className="text-xl font-semibold group-hover:text-white">
              {pm10.toFixed(1)}
              <span className="text-xs font-medium ml-1">μg/m³</span>
            </div>
          </div>
        )}
      </div>

      {/* Filtration Recommendation */}
      <div className="border-t-2 border-black pt-4 bg-black text-white p-3 -mx-6 -mb-6 mt-4 flex items-center justify-between">
        <div className="text-xs font-medium uppercase tracking-wider">Recommended Filtration</div>
        <div className="flex items-center gap-2 font-semibold uppercase">
          <span>{filtration.icon}</span>
          <span>{filtration.level}</span>
        </div>
      </div>
    </div>
  )
}
