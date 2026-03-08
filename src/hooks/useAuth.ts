import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store'

export function useAuth() {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const setAuth = useAuthStore((s) => s.setAuth)
  const navigate = useNavigate()

  const login = async (code: string) => {
    setIsLoading(true)
    setError(null)
    
    try {
      const res = await fetch('/api/auth/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code }),
      })
      const data = await res.json()
      
      if (data.valid) {
        setAuth(data.token)
        navigate('/dashboard')
      } else {
        setError('Invalid access code')
      }
    } catch {
      setError('Connection error')
    } finally {
      setIsLoading(false)
    }
  }

  return { login, isLoading, error }
}
