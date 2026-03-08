import FactorCard from './FactorCard'

interface Factor {
  name: string
  value: number
  unit: string
  delta_24h: number
  sparkline?: number[]
}

interface FactorGridProps {
  factors: Record<string, Factor>
}

export default function FactorGrid({ factors }: FactorGridProps) {
  const factorKeys = ['btc_usd', 'fear_greed', 'funding_rate', 'mvrv', 'dxy', 'vix', 'dvol', 'cb_premium']

  return (
    <div className="grid grid-cols-4 gap-4">
      {factorKeys.map((key) => {
        const factor = factors[key]
        if (!factor) return null
        return (
          <FactorCard
            key={key}
            name={factor.name}
            value={factor.value}
            unit={factor.unit}
            delta_24h={factor.delta_24h}
            sparkline={factor.sparkline}
          />
        )
      })}
    </div>
  )
}
