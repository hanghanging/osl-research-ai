import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import Terminal from './pages/Terminal'
import Watchlist from './pages/Watchlist'
import Reports from './pages/Reports'
import PromptLibrary from './pages/PromptLibrary'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/terminal" element={<Terminal />} />
              <Route path="/watchlist" element={<Watchlist />} />
              <Route path="/reports" element={<Reports />} />
              <Route path="/prompts" element={<PromptLibrary />} />
            </Routes>
          </ProtectedRoute>
        }
      />
    </Routes>
  )
}
