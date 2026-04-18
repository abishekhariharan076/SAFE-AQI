export default function StatCard({ title, value, unit, trend, icon: Icon }) {
  return (
    <div className="stat-card hover:bg-gray-50 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-4 border-b-2 border-black pb-2">
        <span className="text-black font-medium uppercase tracking-wider text-xs">{title}</span>
        {Icon && (
          <div className="p-1 border-2 border-black">
            <Icon className="w-5 h-5 text-black" strokeWidth={2} />
          </div>
        )}
      </div>

      <div className="flex items-end justify-between">
        <div>
          <span className="text-4xl font-semibold text-black">{value}</span>
          {unit && <span className="text-black font-medium text-sm ml-1">{unit}</span>}
        </div>
        {trend && (
          <span className="text-xs font-medium text-black uppercase border border-black px-1 py-0.5 bg-black text-white">
            {trend}
          </span>
        )}
      </div>
    </div>
  )
}
