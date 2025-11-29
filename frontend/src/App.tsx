import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { Swords, Users, Zap, Shield } from 'lucide-react'
import Roster from './components/Roster'
import TeamBuilder from './components/TeamBuilder'
import FactionWars from './components/FactionWars'
import Settings from './components/Settings'

function App() {
  const location = useLocation()

  const navItems = [
    { path: '/', label: 'Roster', icon: Users },
    { path: '/team-builder', label: 'Team Builder', icon: Swords },
    { path: '/faction-wars', label: 'Faction Wars', icon: Shield },
    { path: '/settings', label: 'Settings', icon: Zap },
  ]

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="bg-rsl-dark border-b border-purple-900/50">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-rsl-gold">
              Raid Team Manager
            </h1>
            <nav className="flex gap-2">
              {navItems.map(({ path, label, icon: Icon }) => (
                <Link
                  key={path}
                  to={path}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                    location.pathname === path
                      ? 'bg-purple-700 text-white'
                      : 'text-gray-400 hover:text-white hover:bg-rsl-dark'
                  }`}
                >
                  <Icon size={18} />
                  {label}
                </Link>
              ))}
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<Roster />} />
          <Route path="/team-builder" element={<TeamBuilder />} />
          <Route path="/faction-wars" element={<FactionWars />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
