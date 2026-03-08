import { useState } from 'react'
import Sidebar from '../components/layout/Sidebar'
import TopBar from '../components/layout/TopBar'
import StatusBar from '../components/layout/StatusBar'
import GlowButton from '../components/ui/GlowButton'

const reportTypes = ['Market Brief', 'Risk Report', 'Trade Setup', 'Weekly Summary']
const assets = ['BTC', 'ETH', 'SOL', 'BNB', 'MSTR', 'COIN']

export default function Reports() {
  const [selectedType, setSelectedType] = useState('Market Brief')
  const [selectedAssets, setSelectedAssets] = useState<string[]>(['BTC'])
  const [isGenerating, setIsGenerating] = useState(false)

  const toggleAsset = (asset: string) => {
    setSelectedAssets(prev => 
      prev.includes(asset) 
        ? prev.filter(a => a !== asset)
        : [...prev, asset]
    )
  }

  return (
    <div className="h-screen flex flex-col">
      <TopBar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-auto p-6">
          <h1 className="text-2xl font-mono mb-6">Reports</h1>

          <div className="flex gap-4 mb-6">
            {reportTypes.map((type) => (
              <button
                key={type}
                onClick={() => setSelectedType(type)}
                className={`px-4 py-2 rounded-lg border transition-colors ${
                  selectedType === type
                    ? 'bg-accent-green/10 border-accent-green text-accent-green'
                    : 'border-border text-text-secondary hover:border-accent-green/50'
                }`}
              >
                {type}
              </button>
            ))}
          </div>

          <div className="card mb-6">
            <h3 className="text-sm text-text-secondary mb-3">Select Assets</h3>
            <div className="flex flex-wrap gap-2">
              {assets.map((asset) => (
                <button
                  key={asset}
                  onClick={() => toggleAsset(asset)}
                  className={`px-3 py-1 rounded text-sm transition-colors ${
                    selectedAssets.includes(asset)
                      ? 'bg-accent-green/20 text-accent-green border border-accent-green/30'
                      : 'bg-bg-tertiary text-text-secondary hover:text-text-primary'
                  }`}
                >
                  {asset}
                </button>
              ))}
            </div>
          </div>

          <div className="card mb-6">
            <h3 className="text-sm text-text-secondary mb-3">Date Range</h3>
            <div className="flex gap-4">
              <input type="date" className="input-dark" />
              <span className="self-center text-text-secondary">to</span>
              <input type="date" className="input-dark" />
            </div>
          </div>

          <GlowButton onClick={() => setIsGenerating(true)} disabled={selectedAssets.length === 0}>
            Generate Report
          </GlowButton>

          {isGenerating && (
            <div className="mt-6 card">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-2 h-2 rounded-full bg-accent-green animate-pulse"></div>
                <span className="text-sm">Generating report...</span>
              </div>
              <div className="h-32 bg-bg-tertiary rounded animate-pulse"></div>
            </div>
          )}
        </main>
      </div>
      <StatusBar />
    </div>
  )
}
