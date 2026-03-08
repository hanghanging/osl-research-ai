import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { motion } from 'framer-motion'

const bootLines = [
  "OSL Research AI v2.0",
  "Loading market data modules...",
  "Connecting to data feeds...",
  "Initializing AI models...",
  "System ready.",
]

export default function Login() {
  const [code, setCode] = useState('')
  const [bootIndex, setBootIndex] = useState(0)
  const [showInput, setShowInput] = useState(false)
  const { login, isLoading, error } = useAuth()
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    
    canvas.width = window.innerWidth
    canvas.height = window.innerHeight
    
    const chars = '01アイウエオカキクケコサシスセソタチツテトナニヌネノ'
    const fontSize = 14
    const columns = Math.floor(canvas.width / fontSize)
    const drops: number[] = Array(columns).fill(1)
    
    const draw = () => {
      ctx.fillStyle = 'rgba(8, 12, 18, 0.05)'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.fillStyle = '#00FF88'
      ctx.font = `${fontSize}px monospace`
      
      for (let i = 0; i < drops.length; i++) {
        const char = chars[Math.floor(Math.random() * chars.length)]
        ctx.fillText(char, i * fontSize, drops[i] * fontSize)
        if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
          drops[i] = 0
        }
        drops[i]++
      }
    }
    
    const interval = setInterval(draw, 50)
    
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    if (bootIndex < bootLines.length) {
      const timer = setTimeout(() => setBootIndex(bootIndex + 1), 400)
      return () => clearTimeout(timer)
    } else {
      setTimeout(() => setShowInput(true), 500)
    }
  }, [bootIndex])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    login(code)
  }

  return (
    <div className="min-h-screen bg-bg-primary flex items-center justify-center relative overflow-hidden">
      <canvas ref={canvasRef} className="absolute inset-0 pointer-events-none" />
      
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative z-10 w-full max-w-md"
      >
        <div className="card p-8">
          <div className="text-center mb-8">
            <h1 className="font-mono text-3xl text-accent-green mb-2">OSL · RESEARCH</h1>
            <p className="text-text-secondary text-sm">Institutional Crypto Intelligence</p>
          </div>

          <div className="mb-6 space-y-1">
            {bootLines.slice(0, bootIndex).map((line, i) => (
              <motion.p
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                className="font-mono text-xs text-text-secondary"
              >
                <span className="text-accent-green">$</span> {line}
              </motion.p>
            ))}
          </div>

          {showInput && (
            <motion.form
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              onSubmit={handleSubmit}
              className="space-y-4"
            >
              <div>
                <label className="block text-sm text-text-secondary mb-2">Access Code</label>
                <input
                  type="password"
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  className="input-dark w-full"
                  placeholder="Enter access code..."
                  autoFocus
                />
              </div>
              
              {error && (
                <p className="text-accent-red text-sm">{error}</p>
              )}
              
              <button
                type="submit"
                disabled={!code.trim() || isLoading}
                className="btn-primary w-full"
              >
                {isLoading ? 'Verifying...' : 'Initialize Session'}
              </button>
              
              <p className="text-xs text-text-secondary text-center mt-4">
                Access codes: OSL2026, RESEARCH01, ADAM2026
              </p>
            </motion.form>
          )}
        </div>
      </motion.div>
    </div>
  )
}
