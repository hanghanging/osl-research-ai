import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/layout/Sidebar'
import TopBar from '../components/layout/TopBar'
import StatusBar from '../components/layout/StatusBar'
import TerminalCard from '../components/ui/TerminalCard'
import { PROMPTS } from '../lib/constants'

const categories = ['All', 'Market Analysis', 'Risk', 'Trade Setup', 'Research', 'Macro']

export default function PromptLibrary() {
  const [selectedCategory, setSelectedCategory] = useState('All')
  const navigate = useNavigate()

  const filteredPrompts = selectedCategory === 'All'
    ? PROMPTS
    : PROMPTS.filter(p => p.category === selectedCategory)

  return (
    <div className="h-screen flex flex-col">
      <TopBar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-auto p-6">
          <h1 className="text-2xl font-mono mb-6">Prompt Library</h1>

          <div className="flex gap-2 mb-6">
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-3 py-1.5 rounded text-sm transition-colors ${
                  selectedCategory === cat
                    ? 'bg-accent-green/20 text-accent-green border border-accent-green/30'
                    : 'bg-bg-tertiary text-text-secondary hover:text-text-primary border border-transparent'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>

          <div className="grid grid-cols-3 gap-4">
            {filteredPrompts.map((prompt) => (
              <TerminalCard key={prompt.id}>
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 text-xs bg-accent-blue/20 text-accent-blue rounded">
                      {prompt.category}
                    </span>
                  </div>
                  <h3 className="font-medium">{prompt.title}</h3>
                  <p className="text-sm text-text-secondary">{prompt.description}</p>
                  <button
                    onClick={() => navigate('/terminal')}
                    className="text-xs text-accent-green hover:underline"
                  >
                    Try: {prompt.example}
                  </button>
                </div>
              </TerminalCard>
            ))}
          </div>
        </main>
      </div>
      <StatusBar />
    </div>
  )
}
