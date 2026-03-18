import { useEffect, useState } from 'react'
import { f1Api } from '../utils/api'

interface TeamStat {
  team: string
  races: number
  avg_delta: number
  efficiency_pct: number
  optimal_count: number
}

interface DriverStat {
  driver: string
  team: string
  races: number
  avg_delta: number
  best_delta: number
}

interface RaceSummary {
  round_number: number
  event_name: string
  best_driver: string
  best_team: string
  best_delta: number
}

interface LeaderboardData {
  year: number
  races_analyzed: number
  team_standings: TeamStat[]
  driver_standings: DriverStat[]
  race_summaries: RaceSummary[]
}

const TEAM_COLORS: Record<string, string> = {
  'Mercedes':        '#00D2BE',
  'Red Bull Racing': '#3671C6',
  'Ferrari':         '#E8002D',
  'McLaren':         '#FF8000',
  'Aston Martin':    '#358C75',
  'Alpine':          '#FF87BC',
  'Williams':        '#64C4FF',
  'Racing Bulls':    '#6692FF',
  'Haas F1 Team':    '#B6BABD',
  'Audi':            '#E5E5E5',
  'Cadillac':        '#C8A2C8',
}

export default function LeaderboardPage() {
  const [data, setData] = useState<LeaderboardData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [tab, setTab] = useState<'teams' | 'drivers' | 'races'>('teams')

  useEffect(() => {
    fetch('http://localhost:8000/api/season/2026/leaderboard')
      .then(r => r.json())
      .then(setData)
      .catch(() => setError('Failed to load leaderboard'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-1 h-5 bg-f1red rounded-full" />
          <span className="text-f1red text-sm font-medium uppercase tracking-widest">
            2026 Season
          </span>
        </div>
        <h1 className="text-3xl font-bold">Strategy Leaderboard</h1>
        <p className="text-gray-400 mt-1 text-sm">
          {data ? `${data.races_analyzed} races analyzed` : 'Loading...'}
          {' · '}Ranked by strategy efficiency vs optimal
        </p>
      </div>

      {loading && (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="w-8 h-8 border-2 border-f1red border-t-transparent
                            rounded-full animate-spin mx-auto mb-3" />
            <p className="text-gray-400 text-sm">
              Analyzing all 2026 races...
            </p>
            <p className="text-gray-600 text-xs mt-1">
              This may take a minute
            </p>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-900/20 border border-red-800 rounded-lg p-4 text-red-400">
          {error}
        </div>
      )}

      {!loading && !error && data && (
        <>
          {/* Summary stats */}
          <div className="grid grid-cols-3 gap-4 mb-8">
            <div className="bg-f1card border border-f1border rounded-lg p-4">
              <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                Races analyzed
              </div>
              <div className="text-2xl font-bold">{data.races_analyzed}</div>
            </div>
            <div className="bg-f1card border border-f1border rounded-lg p-4">
              <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                Best strategy team
              </div>
              <div className="text-2xl font-bold" style={{
                color: TEAM_COLORS[data.team_standings[0]?.team] || '#fff'
              }}>
                {data.team_standings[0]?.team || '—'}
              </div>
            </div>
            <div className="bg-f1card border border-f1border rounded-lg p-4">
              <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                Best strategy driver
              </div>
              <div className="text-2xl font-bold">
                {data.driver_standings[0]?.driver || '—'}
              </div>
            </div>
          </div>

          {/* Tabs */}
          <div className="flex gap-1 mb-6 border-b border-f1border">
            {(['teams', 'drivers', 'races'] as const).map(t => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-2 text-sm capitalize transition-colors
                  border-b-2 -mb-px ${
                  tab === t
                    ? 'border-f1red text-white'
                    : 'border-transparent text-gray-500 hover:text-white'
                }`}
              >
                {t}
              </button>
            ))}
          </div>

          {/* Teams tab */}
          {tab === 'teams' && (
            <div className="bg-f1card border border-f1border rounded-lg overflow-hidden">
              <div className="grid grid-cols-12 text-xs uppercase tracking-widest
                              text-gray-500 px-4 py-3 border-b border-f1border">
                <div className="col-span-1">Rank</div>
                <div className="col-span-4">Team</div>
                <div className="col-span-2">Races</div>
                <div className="col-span-2">Avg delta</div>
                <div className="col-span-3">Efficiency</div>
              </div>
              {data.team_standings.map((team, i) => (
                <div
                  key={team.team}
                  className="grid grid-cols-12 px-4 py-3 text-sm items-center
                             border-b border-f1border last:border-0
                             hover:bg-white/5 transition-colors"
                >
                  <div className="col-span-1 font-bold text-gray-400">
                    {i + 1}
                  </div>
                  <div className="col-span-4 flex items-center gap-2">
                    <div
                      className="w-2 h-2 rounded-full flex-shrink-0"
                      style={{
                        backgroundColor: TEAM_COLORS[team.team] || '#888'
                      }}
                    />
                    <span className="font-medium">{team.team}</span>
                  </div>
                  <div className="col-span-2 text-gray-400">{team.races}</div>
                  <div className={`col-span-2 font-semibold ${
                    Math.abs(team.avg_delta) < 5
                      ? 'text-green-400'
                      : Math.abs(team.avg_delta) < 15
                      ? 'text-yellow-400'
                      : 'text-red-400'
                  }`}>
                    {team.avg_delta > 0 ? '+' : ''}{team.avg_delta}s
                  </div>
                  <div className="col-span-3">
                    <div className="flex items-center gap-2">
                      <div className="flex-1 bg-gray-800 rounded-full h-1.5">
                        <div
                          className="h-1.5 rounded-full bg-f1red"
                          style={{
                            width: `${Math.min(team.efficiency_pct, 100)}%`
                          }}
                        />
                      </div>
                      <span className="text-xs text-gray-400 w-10">
                        {team.efficiency_pct}%
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Drivers tab */}
          {tab === 'drivers' && (
            <div className="bg-f1card border border-f1border rounded-lg overflow-hidden">
              <div className="grid grid-cols-12 text-xs uppercase tracking-widest
                              text-gray-500 px-4 py-3 border-b border-f1border">
                <div className="col-span-1">Rank</div>
                <div className="col-span-2">Driver</div>
                <div className="col-span-4">Team</div>
                <div className="col-span-2">Races</div>
                <div className="col-span-2">Avg delta</div>
                <div className="col-span-1">Best</div>
              </div>
              {data.driver_standings.map((d, i) => (
                <div
                  key={d.driver}
                  className="grid grid-cols-12 px-4 py-3 text-sm items-center
                             border-b border-f1border last:border-0
                             hover:bg-white/5 transition-colors"
                >
                  <div className="col-span-1 font-bold text-gray-400">
                    {i + 1}
                  </div>
                  <div className="col-span-2 font-semibold">{d.driver}</div>
                  <div className="col-span-4 flex items-center gap-2">
                    <div
                      className="w-2 h-2 rounded-full flex-shrink-0"
                      style={{
                        backgroundColor: TEAM_COLORS[d.team] || '#888'
                      }}
                    />
                    <span className="text-gray-400 text-xs">{d.team}</span>
                  </div>
                  <div className="col-span-2 text-gray-400">{d.races}</div>
                  <div className={`col-span-2 font-semibold ${
                    Math.abs(d.avg_delta) < 5
                      ? 'text-green-400'
                      : Math.abs(d.avg_delta) < 15
                      ? 'text-yellow-400'
                      : 'text-red-400'
                  }`}>
                    {d.avg_delta > 0 ? '+' : ''}{d.avg_delta}s
                  </div>
                  <div className="col-span-1 text-xs text-gray-500">
                    {d.best_delta.toFixed(1)}s
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Races tab */}
          {tab === 'races' && (
            <div className="space-y-3">
              {data.race_summaries.map(race => (
                <div
                  key={race.round_number}
                  className="bg-f1card border border-f1border rounded-lg p-4
                             flex items-center gap-4"
                >
                  <div className="text-xs text-gray-500 w-16">
                    R{race.round_number}
                  </div>
                  <div className="flex-1">
                    <div className="font-medium text-sm">{race.event_name}</div>
                    <div className="text-xs text-gray-500 mt-0.5">
                      Best: {race.best_driver} ({race.best_team})
                    </div>
                  </div>
                  <div className={`text-sm font-semibold ${
                    Math.abs(race.best_delta) < 5
                      ? 'text-green-400' : 'text-yellow-400'
                  }`}>
                    {race.best_delta > 0 ? '+' : ''}
                    {race.best_delta.toFixed(1)}s from optimal
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  )
}