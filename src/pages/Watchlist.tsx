import { useState } from 'react'
import Sidebar from '../components/layout/Sidebar'
import TopBar from '../components/layout/TopBar'
import StatusBar from '../components/layout/StatusBar'
import Badge from '../components/ui/Badge'
import GlowButton from '../components/ui/GlowButton'
import { DEFAULT_WATCHLIST } from '../lib/constants'

export default function Watchlist() {
  const [selectedAsset, setSelectedAsset] = useState<string | null>(null)

  return (
    <div className="h-screen flex flex-col">
      <TopBar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-auto p-6">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-2xl font-mono">My Watchlist</h1>
            <GlowButton>+ Add Asset</GlowButton>
          </div>

          <div className="card overflow-hidden">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left py-3 px-4 text-text-secondary font-medium">Asset</th>
                  <th className="text-right py-3 px-4 text-text-secondary font-medium">Price</th>
                  <th className="text-right py-3 px-4 text-text-secondary font-medium">24h%</th>
                  <th className="text-right py-3 px-4 text-text-secondary font-medium">7d%</th>
                  <th className="text-right py-3 px-4 text-text-secondary font-medium">Volume</th>
                  <th className="text-right py-3 px-4 text-text-secondary font-medium">Market Cap</th>
                  <th className="text-center py-3 px-4 text-text-secondary font-medium">Signal</th>
                </tr>
              </thead>
              <tbody>
                {DEFAULT_WATCHLIST.map((asset) => (
                  <tr
                    key={asset.symbol}
                    onClick={() => setSelectedAsset(asset.symbol)}
                    className="border-b border-border/50 hover:bg-bg-tertiary cursor-pointer transition-colors"
                  >
                    <td className="py-3 px-4 font-mono text-accent-green">{asset.symbol}</td>
                    <td className="py-3 px-4 text-right font-data">${asset.price.toLocaleString()}</td>
                    <td className={`py-3 px-4 text-right font-data ${asset.change24h >= 0 ? 'number-positive' : 'number-negative'}`}>
                      {asset.change24h >= 0 ? '+' : ''}{asset.change24h.toFixed(2)}%
                    </td>
                    <td className={`py-3 px-4 text-right font-data ${asset.change7d >= 0 ? 'number-positive' : 'number-negative'}`}>
                      {asset.change7d >= 0 ? '+' : ''}{asset.change7d.toFixed(2)}%
                    </td>
                    <td className="py-3 px-4 text-right font-data text-text-secondary">
                      ${(asset.volume / 1e9).toFixed(1)}B
                    </td>
                    <td className="py-3 px-4 text-right font-data text-text-secondary">
                      ${(asset.marketCap / 1e9).toFixed(0)}B
                    </td>
                    <td className="py-3 px-4 text-center">
                      <Badge variant={asset.signal.toLowerCase() as 'bullish' | 'bearish' | 'neutral'}>
                        {asset.signal}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {selectedAsset && (
            <div className="mt-6 card">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-mono text-lg">{selectedAsset}/USD Analysis</h3>
                <button onClick={() => setSelectedAsset(null)} className="text-text-secondary hover:text-text-primary">
                  Close
                </button>
              </div>
              <div className="space-y-2 text-sm">
                <p>• <span className="text-accent-green">Bullish</span> momentum building</p>
                <p>• Volume increasing over past 24h</p>
                <p>• Key support at ${((DEFAULT_WATCHLIST.find(a => a.symbol === selectedAsset)?.price || 0) * 0.95).toFixed(0)}</p>
              </div>
            </div>
          )}
        </main>
      </div>
      <StatusBar />
    </div>
  )
}
