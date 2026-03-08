import { LineChart, Line, ResponsiveContainer } from 'recharts'

interface FactorCardProps {
  name: string
  value: number
  unit: string
  delta_24h: number
  sparkline?: number[]
}

export default function FactorCard({ name, value, unit, delta_24h, sparkline }: FactorCardProps) {
  const isPositive = delta_24h >= 0
  const data = sparkline?.map((v, i) => ({ i, v })) || []
  
  const formatValue = (v: number) => {
    if (name.includes('BTC') || name.includes('ETH')) return v.toLocaleString()
    if (v > 100) return v.toFixed(1)
    if (v > 10) return v.toFixed(2)
    if (v > 1) return v.toFixed(3)
    return v.toFixed(4)
  }

  return (
    <div className="card-hover">
      <div className="flex justify-between items-start mb-2">
        <span className="text-text-secondary text-sm">{name}</span>
        <span className={`text-xs font-data ${isPositive ? 'number-positive' : 'number-negative'}`}>
          {isPositive ? '+' : ''}{delta_24h.toFixed(2)}%
        </span>
      </div>
      <div className="flex items-end gap-2">
        <span className="number-large text-accent-green">
          {formatValue(value)}{unit}
        </span>
      </div>
      {data.length > 0 && (
        <div className="h-10 mt-2">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data}>
              <Line 
                type="monotone" 
                dataKey="v" 
                stroke={isPositive ? '#00FF88' : '#FF4D6D'} 
                strokeWidth={1.5}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}
