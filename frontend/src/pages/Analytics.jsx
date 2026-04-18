import { useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line } from 'recharts'
import { TrendingUp, Calendar, Filter } from 'lucide-react'
import { StatCard } from '../components'

const POLLUTANT_DATA = [
  { name: 'PM2.5', value: 35.2, unit: 'μg/m³', color: '#3b82f6' },
  { name: 'PM10', value: 68.5, unit: 'μg/m³', color: '#10b981' },
  { name: 'O3', value: 42.1, unit: 'ppb', color: '#f59e0b' },
  { name: 'NO2', value: 28.3, unit: 'ppb', color: '#ef4444' },
  { name: 'SO2', value: 12.7, unit: 'ppb', color: '#8b5cf6' },
  { name: 'CO', value: 0.8, unit: 'ppm', color: '#ec4899' },
]

const WEEKLY_DATA = [
  { day: 'Mon', avgAQI: 65, maxAQI: 89 },
  { day: 'Tue', avgAQI: 72, maxAQI: 95 },
  { day: 'Wed', avgAQI: 58, maxAQI: 78 },
  { day: 'Thu', avgAQI: 81, maxAQI: 112 },
  { day: 'Fri', avgAQI: 93, maxAQI: 135 },
  { day: 'Sat', avgAQI: 45, maxAQI: 62 },
  { day: 'Sun', avgAQI: 52, maxAQI: 71 },
]

const CATEGORY_DISTRIBUTION = [
  { name: 'Good', value: 35, color: '#00E400' },
  { name: 'Moderate', value: 45, color: '#FFFF00' },
  { name: 'USG', value: 15, color: '#FF7E00' },
  { name: 'Unhealthy', value: 5, color: '#FF0000' },
]

export default function Analytics() {
  const [period, setPeriod] = useState('7d')

  return (
    <div className="space-y-6">
      {/* Period Selector */}
      <div className="flex items-center justify-between">
        <h3 className="text-white font-semibold text-lg">Analytics Overview</h3>
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-white" />
          <select
            value={period}
            onChange={(e) => setPeriod(e.target.value)}
            className="bg-white/20 text-white border border-white/30 rounded-lg px-3 py-1.5 text-sm focus:outline-none"
          >
            <option value="24h" className="text-gray-800">Last 24 Hours</option>
            <option value="7d" className="text-gray-800">Last 7 Days</option>
            <option value="30d" className="text-gray-800">Last 30 Days</option>
          </select>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Period Average"
          value="68"
          unit="AQI"
          trend="-5% vs prev"
          icon={TrendingUp}
          color="blue"
        />
        <StatCard
          title="Peak AQI"
          value="135"
          unit=""
          trend="Fri 2:00 PM"
          icon={Calendar}
          color="red"
        />
        <StatCard
          title="Good Hours"
          value="142"
          unit="hrs"
          trend="59% of time"
          icon={TrendingUp}
          color="green"
        />
        <StatCard
          title="Unhealthy Hours"
          value="12"
          unit="hrs"
          trend="5% of time"
          icon={TrendingUp}
          color="orange"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Pollutant Breakdown */}
        <div className="card">
          <h4 className="text-lg font-semibold text-gray-800 mb-4">Pollutant Breakdown</h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={POLLUTANT_DATA}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#8884d8" radius={[4, 4, 0, 0]}>
                  {POLLUTANT_DATA.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* AQI Category Distribution */}
        <div className="card">
          <h4 className="text-lg font-semibold text-gray-800 mb-4">AQI Category Distribution</h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={CATEGORY_DISTRIBUTION}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {CATEGORY_DISTRIBUTION.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Weekly Trend */}
      <div className="card">
        <h4 className="text-lg font-semibold text-gray-800 mb-4">Weekly AQI Trend</h4>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={WEEKLY_DATA}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="day" />
              <YAxis domain={[0, 150]} />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="avgAQI"
                stroke="#3b82f6"
                strokeWidth={2}
                name="Average AQI"
              />
              <Line
                type="monotone"
                dataKey="maxAQI"
                stroke="#ef4444"
                strokeWidth={2}
                name="Max AQI"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
