import { AlertTriangle, Shield, CheckCircle } from 'lucide-react'
import { getAQIClass, getAQIEmoji } from '../utils/helpers'

export default function HealthRiskCard({ aqiValue, riskData }) {
  const {
    risk_level,
    general_population,
    sensitive_groups,
    recommended_actions,
  } = riskData

  const aqiClass = getAQIClass(aqiValue)
  const emoji = getAQIEmoji(aqiValue)

  const getSeverityColor = (level) => {
    switch (level.toLowerCase()) {
      case 'low': return 'bg-green-100 text-green-700'
      case 'moderate': return 'bg-yellow-100 text-yellow-700'
      case 'high': return 'bg-orange-100 text-orange-700'
      case 'very high': return 'bg-purple-100 text-purple-700'
      case 'emergency': return 'bg-red-100 text-red-700'
      default: return 'bg-gray-100 text-gray-700'
    }
  }

  return (
    <div className="card">
      <div className="flex items-center gap-3 mb-6 border-b-2 border-black pb-4">
        <AlertTriangle className="w-6 h-6 text-black" strokeWidth={2} />
        <h3 className="text-xl font-semibold text-black uppercase tracking-tight">Health Risk Assessment</h3>
      </div>

      {/* Risk Level Badge */}
      <div className="flex items-center gap-6 mb-8">
        <div>
          <div className="text-xs font-medium text-black uppercase mb-1">Risk Level</div>
          <div className="inline-block px-3 py-1 border-2 border-black bg-black text-white text-sm font-semibold uppercase">
            {risk_level}
          </div>
        </div>
      </div>

      {/* General Population */}
      <div className="mb-6">
        <div className="flex items-center gap-2 mb-2">
          <Shield className="w-4 h-4 text-black" strokeWidth={2} />
          <span className="text-sm font-semibold text-black uppercase">General Population</span>
        </div>
        <p className="text-black text-sm border-2 border-black p-4 shadow-[2px_2px_0_0_rgba(0,0,0,1)] bg-white font-medium">
          {general_population}
        </p>
      </div>

      {/* Sensitive Groups */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-2">
          <AlertTriangle className="w-4 h-4 text-black" strokeWidth={2} />
          <span className="text-sm font-semibold text-black uppercase">Sensitive Groups</span>
        </div>
        <p className="text-black text-sm border-2 border-black p-4 shadow-[2px_2px_0_0_rgba(0,0,0,1)] bg-white font-medium">
          {sensitive_groups}
        </p>
      </div>

      {/* Recommended Actions */}
      <div className="border-t-2 border-dashed border-black pt-6">
        <div className="flex items-center gap-2 mb-4">
          <CheckCircle className="w-4 h-4 text-black" strokeWidth={2} />
          <span className="text-sm font-semibold text-black uppercase">Recommended Actions</span>
        </div>
        <ul className="space-y-3">
          {recommended_actions.map((action, index) => (
            <li key={index} className="flex items-start gap-3 text-sm font-medium text-black bg-white border border-black p-2">
              <CheckCircle className="w-4 h-4 text-black mt-0.5 flex-shrink-0" strokeWidth={2} />
              <span className="uppercase">{action}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
