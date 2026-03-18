import { Link, useLocation } from 'react-router-dom'

export default function Navbar() {
  const location = useLocation()

  const links = [
    { to: '/',            label: 'Season'      },
    { to: '/leaderboard', label: 'Leaderboard' },
    { to: '/strategy/2026/3', label: 'Strategy'   },
    { to: '/compare/2026/1',  label: 'Compare'    },
    ]

  return (
    <nav className="border-b border-f1border bg-f1gray sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3">
          <div className="w-1 h-6 bg-f1red rounded-full" />
          <span className="font-bold text-lg tracking-tight">
            F1 Strategy Intelligence
          </span>
        </Link>

        <div className="flex items-center gap-1">
          {links.map(link => (
            <Link
              key={link.to}
              to={link.to}
              className={`px-4 py-1.5 rounded text-sm transition-colors ${
                location.pathname === link.to
                  ? 'bg-f1red text-white'
                  : 'text-gray-400 hover:text-white hover:bg-f1card'
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  )
}