import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/layout/Sidebar'
import TopBar from '../components/layout/TopBar'
import StatusBar from '../components/layout/StatusBar'
import FactorGrid from '../components/market/FactorGrid'
import TerminalCard from '../components/ui/TerminalCard'
import GlowButton from '../components/ui/GlowButton'
import { useMarketData } from '../hooks/useMarketData'

export default function Dashboard() {
  const { factors, news, isLoading } = useMarketData()
  const navigate = useNavigate()

  return (
    <div className="h-screen flex flex-col">
      <TopBar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-auto p-6 bg-bg-primary">
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h1 className="text-2xl font-mono">Market Dashboard</h1>
              <span className="text-text-secondary text-sm">
                {factors?.fetched_at || 'Loading...'}
              </span>
            </div>

            <FactorGrid factors={factors || {}} />

            <div className="grid grid-cols-2 gap-6">
              <TerminalCard title="Latest Headlines">
                <div className="space-y-3">
                  {news?.headlines?.map((item: any, i: number) => (
                    <div key={i} className="flex items-start gap-3">
                      <div className="flex-1">
                        <p className="text-sm text-text-primary line-clamp-2">{item.title}</p>
                        <div className="flex items-center gap-2 mt-1 text-xs text-text-secondary">
                          <span>{item.source}</span>
                          <span>·</span>
                          <span>{item.time}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </TerminalCard>

              <TerminalCard title="AI Market Pulse">
                <div className="space-y-3">
                  {news?.ai_pulse?.map((pulse: string, i: number) => (
                    <div key={i} className="flex items-center gap-3">
                      <span className="w-1.5 h-1.5 rounded-full bg-accent-green"></span>
                      <span className="text-sm text-text-primary">{pulse}</span>
                    </div>
                  ))}
                </div>
              </TerminalCard>
            </div>

            <TerminalCard title="Quick Research">
              <div className="flex gap-3">
                <GlowButton onClick={() => navigate('/terminal')}>BTC Setup</GlowButton>
                <GlowButton onClick={() => navigate('/terminal')} variant="secondary">Risk Check</GlowButton>
                <GlowButton onClick={() => navigate('/terminal')} variant="secondary">Top Signal</GlowButton>
              </div>
            </TerminalCard>
          </div>
        </main>
      </div>
      <StatusBar />
    </div>
  )
}
