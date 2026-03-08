import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Terminal, ListFilter, FileText, BookOpen, Settings, ChevronLeft, ChevronRight } from 'lucide-react'
import { useState } from 'react'

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/terminal', icon: Terminal, label: 'Terminal' },
  { to: '/watchlist', icon: ListFilter, label: 'Watchlist' },
  { to: '/reports', icon: FileText, label: 'Reports' },
  { to: '/prompts', icon: BookOpen, label: 'Prompt Library' },
]

export default function Sidebar() {
  const [collapsed, setCollapsed] = useState(false)

  return (
    <aside className={`bg-bg-secondary border-r border-border h-full flex flex-col transition-all duration-300 ${collapsed ? 'w-16' : 'w-56'}`}>
      <div className="p-4 border-b border-border flex items-center justify-between">
        {!collapsed && <span className="font-mono text-lg text-accent-green">OSL · RESEARCH</span>}
        <button onClick={() => setCollapsed(!collapsed)} className="p-1 hover:bg-bg-tertiary rounded">
          {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
        </button>
      </div>
      <nav className="flex-1 p-2 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              isActive ? 'nav-item-active' : 'nav-item'
            }
          >
            <item.icon size={20} />
            {!collapsed && <span>{item.label}</span>}
          </NavLink>
        ))}
      </nav>
      <div className="p-2 border-t border-border">
        <NavLink to="/settings" className="nav-item">
          <Settings size={20} />
          {!collapsed && <span>Settings</span>}
        </NavLink>
      </div>
    </aside>
  )
}
