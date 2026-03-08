interface BadgeProps {
  variant?: 'bullish' | 'bearish' | 'neutral'
  children: React.ReactNode
}

export default function Badge({ variant = 'neutral', children }: BadgeProps) {
  const colors = {
    bullish: 'bg-accent-green/20 text-accent-green border-accent-green/30',
    bearish: 'bg-accent-red/20 text-accent-red border-accent-red/30',
    neutral: 'bg-text-secondary/20 text-text-secondary border-text-secondary/30',
  }
  
  return (
    <span className={`px-2 py-0.5 text-xs font-medium rounded border ${colors[variant]}`}>
      {children}
    </span>
  )
}
