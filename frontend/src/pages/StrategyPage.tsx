import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { f1Api } from '../utils/api'
import type { StrategyResponse, Stint } from '../utils/api'

const COMPOUND_COLOR: Record<string, string> = {
  'SOFT': '#E8002D',
  'MEDIUM': '#FFF200',
  'HARD': '#FFFFFF',
  'INTERMEDIATE': '#39B54A',
  'WET': '#0067FF',
}

const COMPOUND_BG: Record<string, string> = {
  'SOFT': 'bg-red-900/20 border-red-800 text-red-400',
  'MEDIUM': 'bg-yellow-900/20 border-yellow-800 text-yellow-400',
  'HARD': 'bg-gray-800 border-gray-600 text-gray-200',
  'INTERMEDIATE': 'bg-green-900/20 border-green-800 text-green-400',
  'WET': 'bg-blue-900/20 border-blue-800 text-blue-400',
}

export default function StrategyPage() {
  const { year, round } = useParams()
  const [strategy, setStrategy] = useState<StrategyResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [compound, setCompound] = useState('SOFT')

  const fetchStrategy = (c: string) => {
    if (!year || !round) return
    setLoading(true)
    setError('')
    f1Api.getStrategy(Number(year), Number(round), c)
      .then(res => setStrategy(res.data))
      .catch(() => setError('Failed to load strategy. Try a different compound.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchStrategy(compound) }, [year, round])

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-1 h-5 bg-f1red rounded-full" />
          <span className="text-f1red text-sm font-medium uppercase tracking-widest">
            Strategy Optimizer
          </span>
        </div>
        <div className="flex items-start justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-3xl font-bold">
              {strategy?.event || `Round ${round}`}
            </h1>
            <p className="text-gray-400 mt-1 text-sm">
              {year} · Optimal strategy via dynamic programming
            </p>
          </div>

          {/* Compound selector */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-500 uppercase tracking-wider">
              Starting on
            </span>
            {['SOFT', 'MEDIUM', 'HARD'].map(c => (
              <button
                key={c}
                onClick={() => { setCompound(c); fetchStrategy(c) }}
                className={`px-3 py-1.5 rounded text-xs font-medium border transition-all ${
                  compound === c
                    ? COMPOUND_BG[c]
                    : 'border-f1border text-gray-500 hover:text-white'
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
      </div>

      {loading && (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="w-8 h-8 border-2 border-f1red border-t-transparent
                            rounded-full animate-spin mx-auto mb-3" />
            <p className="text-gray-400 text-sm">Computing optimal strategy...</p>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-900/20 border border-red-800 rounded-lg p-4 text-red-400">
          {error}
        </div>
      )}

      {!loading && !error && strategy && (
        <>
          {/* Summary cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            <StatCard
              label="Total race time"
              value={strategy.optimal_time_str}
              highlight
            />
            <StatCard
              label="Pit stops"
              value={`${strategy.num_pit_stops} stop${strategy.num_pit_stops !== 1 ? 's' : ''}`}
            />
            <StatCard
              label="Total laps"
              value={`${strategy.total_laps} laps`}
            />
            <StatCard
              label="Stints"
              value={`${strategy.stints.length} stints`}
            />
          </div>

          {/* Strategy timeline */}
          <div className="bg-f1card border border-f1border rounded-lg p-6 mb-6">
            <h2 className="text-sm uppercase tracking-widest text-gray-500 mb-6">
              Stint timeline
            </h2>

            {/* Visual bar */}
            <div className="flex rounded-full overflow-hidden h-8 mb-6 gap-0.5">
              {strategy.stints.map((stint, i) => (
                <div
                  key={i}
                  className="flex items-center justify-center text-xs font-bold
                             transition-all hover:opacity-80"
                  style={{
                    width: `${(stint.laps / strategy.total_laps) * 100}%`,
                    backgroundColor: COMPOUND_COLOR[stint.compound] || '#888',
                    color: stint.compound === 'MEDIUM' ? '#000' : 
                           stint.compound === 'HARD' ? '#000' : '#fff',
                  }}
                  title={`${stint.compound} · ${stint.laps} laps`}
                >
                  {stint.laps > 5 ? stint.compound[0] : ''}
                </div>
              ))}
            </div>

            {/* Lap markers */}
            <div className="flex justify-between text-xs text-gray-600 mb-8 px-0">
              <span>Lap 1</span>
              {strategy.pit_stops.map(p => (
                <span key={p.lap} className="text-f1red">Lap {p.lap}</span>
              ))}
              <span>Lap {strategy.total_laps}</span>
            </div>

            {/* Stint breakdown */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {strategy.stints.map((stint, i) => (
                <StintCard key={i} stint={stint} index={i}
                           isPit={i > 0}
                           pitLap={strategy.pit_stops[i - 1]?.lap} />
              ))}
            </div>
          </div>

          {/* Pit stop details */}
          <div className="bg-f1card border border-f1border rounded-lg p-6">
            <h2 className="text-sm uppercase tracking-widest text-gray-500 mb-4">
              Pit stop windows
            </h2>
            <div className="space-y-3">
              {strategy.pit_stops.map((pit, i) => (
                <div
                  key={i}
                  className="flex items-center gap-4 p-3 
                             bg-black/20 rounded-lg border border-f1border"
                >
                  <div className="w-8 h-8 rounded-full bg-f1red/20 border border-f1red
                                  flex items-center justify-center text-f1red 
                                  text-xs font-bold flex-shrink-0">
                    {i + 1}
                  </div>
                  <div>
                    <div className="font-semibold text-sm">Lap {pit.lap}</div>
                    <div className="text-xs text-gray-400">{pit.action}</div>
                  </div>
                  <div className="ml-auto text-xs text-gray-500">
                    +22s pit stop loss
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-4 pt-4 border-t border-f1border text-xs text-gray-600">
              Strategy computed using dynamic programming on state graph
              (lap, compound, tire_age) — minimizing total race time
            </div>
          </div>
        </>
      )}
    </div>
  )
}

function StatCard({
  label, value, highlight = false
}: {
  label: string
  value: string
  highlight?: boolean
}) {
  return (
    <div className={`rounded-lg p-4 border ${
      highlight
        ? 'bg-f1red/10 border-f1red/50'
        : 'bg-f1card border-f1border'
    }`}>
      <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
        {label}
      </div>
      <div className={`text-xl font-bold ${highlight ? 'text-f1red' : ''}`}>
        {value}
      </div>
    </div>
  )
}

function StintCard({
  stint, index, isPit, pitLap
}: {
  stint: Stint
  index: number
  isPit: boolean
  pitLap?: number
}) {
  return (
    <div className="bg-black/20 rounded-lg p-4 border border-f1border">
      {isPit && pitLap && (
        <div className="text-xs text-f1red mb-2 flex items-center gap-1">
          <span>⬤</span>
          <span>Pit on lap {pitLap}</span>
        </div>
      )}
      <div className="flex items-center gap-3 mb-3">
        <div
          className="w-3 h-3 rounded-full flex-shrink-0"
          style={{ backgroundColor: COMPOUND_COLOR[stint.compound] || '#888' }}
        />
        <span className="font-bold text-sm">Stint {index + 1}</span>
        <span className={`text-xs px-2 py-0.5 rounded-full border ml-auto
          ${COMPOUND_BG[stint.compound] || 'border-gray-700 text-gray-400'}`}>
          {stint.compound}
        </span>
      </div>
      <div className="grid grid-cols-3 gap-2 text-center">
        <div>
          <div className="text-xs text-gray-500">Start</div>
          <div className="font-semibold text-sm">L{stint.start_lap}</div>
        </div>
        <div>
          <div className="text-xs text-gray-500">End</div>
          <div className="font-semibold text-sm">L{stint.end_lap}</div>
        </div>
        <div>
          <div className="text-xs text-gray-500">Laps</div>
          <div className="font-semibold text-sm">{stint.laps}</div>
        </div>
      </div>
    </div>
  )
}