import { LineChart, Line, ResponsiveContainer } from 'recharts'

interface MiniChartProps {
  data: number[]
  color?: string
}

export default function MiniChart({ data, color = '#00FF88' }: MiniChartProps) {
  const chartData = data.map((v, i) => ({ i, v }))
  
  return (
    <div className="h-10 w-20">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <Line 
            type="monotone" 
            dataKey="v" 
            stroke={color} 
            strokeWidth={1.5}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
