import { useAuthStore, useAppStore } from '../../store'
import { LogOut } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function TopBar() {
  const logout = useAuthStore((s) => s.logout)
  const { language, setLanguage } = useAppStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <header className="h-14 bg-bg-secondary border-b border-border flex items-center justify-between px-4">
      <div className="flex items-center gap-2">
        <span className="font-mono text-xl text-accent-green">OSL</span>
        <span className="text-text-secondary">·</span>
        <span className="font-mono text-xl text-text-primary">RESEARCH</span>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 text-sm">
          <span className="w-2 h-2 rounded-full bg-accent-green animate-pulse-glow"></span>
          <span className="text-accent-green">LIVE</span>
          <span className="text-text-secondary">·</span>
          <span className="text-text-secondary">MARKET DATA SYNCED</span>
          <span className="text-text-secondary">·</span>
          <span className="text-text-secondary font-data text-xs">{new Date().toISOString().slice(11, 19)} UTC</span>
          <span className="text-text-secondary">·</span>
          <span className="text-accent-green">LLM AUTHORIZED</span>
        </div>

        <div className="flex items-center gap-1 ml-4">
          {(['zh', 'en', 'yue'] as const).map((lang) => (
            <button
              key={lang}
              onClick={() => setLanguage(lang)}
              className={`px-2 py-1 text-xs rounded ${
                language === lang 
                  ? 'bg-accent-green/20 text-accent-green border border-accent-green/30' 
                  : 'text-text-secondary hover:text-text-primary'
              }`}
            >
              {lang === 'zh' ? '中文' : lang === 'en' ? 'EN' : '粵語'}
            </button>
          ))}
        </div>

        <button onClick={handleLogout} className="p-2 hover:bg-bg-tertiary rounded-lg text-text-secondary hover:text-accent-red">
          <LogOut size={18} />
        </button>
      </div>
    </header>
  )
}
