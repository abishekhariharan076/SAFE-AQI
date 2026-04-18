import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts'
import { getAQIColor } from '../utils/helpers'

export default function AQITrendChart({ data }) {
  if (!data || !data.hours || !data.values || data.hours.length === 0) {
    return (
      <div className="h-64 flex flex-col items-center justify-center text-gray-500">
        <span className="text-sm">Waiting for trend data...</span>
      </div>
    )
  }

  const { hours, values } = data

  // Transform data for Recharts
  const chartData = hours.map((hour, index) => ({
    time: hour,
    aqi: values[index],
    category: getAQICategory(values[index]),
  }))

  // Get gradient color based on current AQI
  const currentAQI = values[values.length - 1]
  const gradientColor = getAQIColor(currentAQI)

  return (
    <div className="h-64 border-2 border-black p-4 bg-white shadow-[4px_4px_0_0_rgba(0,0,0,1)]">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#000000" opacity={0.2} vertical={false} />
          <XAxis
            dataKey="time"
            tick={{ fontSize: 12, fill: '#000000', fontWeight: 'bold' }}
            tickFormatter={(value) => value.replace(':00', '')}
            axisLine={{ stroke: '#000000', strokeWidth: 2 }}
            tickLine={{ stroke: '#000000', strokeWidth: 2 }}
          />
          <YAxis
            domain={[0, 300]}
            tick={{ fontSize: 12, fill: '#000000', fontWeight: 'bold' }}
            tickFormatter={(value) => value}
            axisLine={{ stroke: '#000000', strokeWidth: 2 }}
            tickLine={{ stroke: '#000000', strokeWidth: 2 }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#ffffff',
              border: '2px solid #000000',
              borderRadius: '0',
              boxShadow: '4px 4px 0 0 rgba(0,0,0,1)',
              fontWeight: 'bold',
              color: '#000000'
            }}
            labelStyle={{ color: '#000000', fontSize: '12px', fontWeight: '900', textTransform: 'uppercase' }}
            itemStyle={{ color: '#000000', fontWeight: 'bold' }}
            formatter={(value) => [value, 'AQI']}
          />
          <Line
            type="step"
            dataKey="aqi"
            stroke="#000000"
            strokeWidth={2}
            dot={{ r: 4, fill: '#ffffff', stroke: '#000000', strokeWidth: 2 }}
            activeDot={{ r: 6, fill: '#000000', stroke: '#ffffff', strokeWidth: 2 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

function getAQICategory(aqiValue) {
  if (aqiValue <= 50) return 'Good'
  if (aqiValue <= 100) return 'Moderate'
  if (aqiValue <= 150) return 'Unhealthy for Sensitive Groups'
  if (aqiValue <= 200) return 'Unhealthy'
  if (aqiValue <= 300) return 'Very Unhealthy'
  return 'Hazardous'
}
