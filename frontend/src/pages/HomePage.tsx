import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { f1Api } from '../utils/api'
import type { RaceEvent } from '../utils/api'

const FLAG: Record<string, string> = {
  'Australia': '🇦🇺', 'China': '🇨🇳', 'Japan': '🇯🇵',
  'Bahrain': '🇧🇭', 'Saudi Arabia': '🇸🇦', 'United States': '🇺🇸',
  'Italy': '🇮🇹', 'Monaco': '🇲🇨', 'Spain': '🇪🇸',
  'Canada': '🇨🇦', 'Austria': '🇦🇹', 'United Kingdom': '🇬🇧',
  'Hungary': '🇭🇺', 'Belgium': '🇧🇪', 'Netherlands': '🇳🇱',
  'Azerbaijan': '🇦🇿', 'Singapore': '🇸🇬', 'Mexico': '🇲🇽',
  'Brazil': '🇧🇷', 'Qatar': '🇶🇦', 'UAE': '🇦🇪',
  'AU': '🇦🇺', 'CN': '🇨🇳', 'JP': '🇯🇵',
  'BH': '🇧🇭', 'SA': '🇸🇦', 'US': '🇺🇸',
  'IT': '🇮🇹', 'MC': '🇲🇨', 'ES': '🇪🇸',
  'CA': '🇨🇦', 'AT': '🇦🇹', 'GB': '🇬🇧',
  'HU': '🇭🇺', 'BE': '🇧🇪', 'NL': '🇳🇱',
  'AZ': '🇦🇿', 'SG': '🇸🇬', 'MX': '🇲🇽',
  'BR': '🇧🇷', 'QA': '🇶🇦', 'AE': '🇦🇪',
}

export default function HomePage() {
  const [races, setRaces] = useState<RaceEvent[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    f1Api.getSeason(2026)
      .then(res => setRaces(res.data.races))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="flex items-center justify-center h-96">
      <div className="text-gray-400 text-sm animate-pulse">
        Loading 2026 season...
      </div>
    </div>
  )

  const completed = races.filter(r => r.status === 'completed')
  const upcoming  = races.filter(r => r.status === 'upcoming')

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      {/* Header */}
      <div className="mb-10">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-1 h-5 bg-f1red rounded-full" />
          <span className="text-f1red text-sm font-medium uppercase tracking-widest">
            2026 Season
          </span>
        </div>
        <h1 className="text-3xl font-bold">Race Calendar</h1>
        <p className="text-gray-400 mt-1 text-sm">
          {completed.length} races completed · {upcoming.length} remaining
        </p>
      </div>

      {/* Completed races */}
      {completed.length > 0 && (
        <div className="mb-10">
          <h2 className="text-xs uppercase tracking-widest text-gray-500 mb-4">
            Completed
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {completed.map(race => (
              <RaceCard key={race.round_number} race={race} />
            ))}
          </div>
        </div>
      )}

      {/* Upcoming races */}
      <div>
        <h2 className="text-xs uppercase tracking-widest text-gray-500 mb-4">
          Upcoming
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {upcoming.map(race => (
            <RaceCard key={race.round_number} race={race} />
          ))}
        </div>
      </div>
    </div>
  )
}

function RaceCard({ race }: { race: RaceEvent }) {
  const flag = FLAG[race.country] || '🏁'
  const date = new Date(race.event_date).toLocaleDateString('en-US', {
    month: 'short', day: 'numeric'
  })

  return (
    <div className="bg-f1card border border-f1border rounded-lg p-4 
                    hover:border-f1red transition-colors group">
      <div className="flex items-start justify-between mb-3">
        <span className="text-2xl">{flag}</span>
        <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
          race.status === 'completed'
            ? 'bg-green-900/40 text-green-400'
            : 'bg-gray-800 text-gray-400'
        }`}>
          {race.status === 'completed' ? 'Completed' : date}
        </span>
      </div>

      <div className="mb-1 text-xs text-gray-500 uppercase tracking-wider">
        Round {race.round_number}
      </div>
      <h3 className="font-semibold text-sm mb-4 leading-tight">
        {race.event_name}
      </h3>

      <div className="flex gap-2">
        {race.status === 'completed' && (
          <>
            <Link
              to={`/race/2026/${race.round_number}`}
              className="flex-1 text-center text-xs py-1.5 rounded 
                         bg-f1red hover:bg-red-700 transition-colors"
            >
              Predictions
            </Link>
            <Link
              to={`/compare/2026/${race.round_number}`}
              className="flex-1 text-center text-xs py-1.5 rounded 
                         border border-f1border hover:border-gray-500 
                         transition-colors text-gray-300"
            >
              Compare
            </Link>
          </>
        )}
        {race.status === 'upcoming' && (
          <Link
            to={`/strategy/2026/${race.round_number}`}
            className="flex-1 text-center text-xs py-1.5 rounded 
                       border border-f1border hover:border-f1red 
                       transition-colors text-gray-300 hover:text-white"
          >
            Strategy Preview
          </Link>
        )}
      </div>
    </div>
  )
}