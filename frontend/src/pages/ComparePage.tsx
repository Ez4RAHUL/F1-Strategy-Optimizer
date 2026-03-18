import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { f1Api } from '../utils/api'
import type { CompareResponse, Stint } from '../utils/api'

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

const DRIVERS = [
  'VER', 'NOR', 'LEC', 'PIA', 'SAI', 'RUS',
  'HAM', 'ALO', 'GAS', 'STR', 'ANT', 'HAD',
  'HUL', 'BEA', 'OCO', 'LAW', 'ALB', 'BOT',
  'COL', 'BOR', 'LIN', 'PER',
]

export default function ComparePage() {
  const { year, round } = useParams()
  const [result, setResult] = useState<CompareResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [driver, setDriver] = useState('VER')

  const fetchCompare = (d: string) => {
    if (!year || !round) return
    setLoading(true)
    setError('')
    setResult(null)
    f1Api.compareStrategy(Number(year), Number(round), d)
      .then(res => setResult(res.data))
      .catch(() => setError('No data found for this driver at this race.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchCompare(driver) }, [year, round])

  const deltaPositive = result && result.time_delta > 0

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-1 h-5 bg-f1red rounded-full" />
          <span className="text-f1red text-sm font-medium uppercase tracking-widest">
            Strategy Comparator
          </span>
        </div>
        <div className="flex items-start justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-3xl font-bold">
              {result?.event || `Round ${round}`}
            </h1>
            <p className="text-gray-400 mt-1 text-sm">
              {year} · Actual strategy vs optimal
            </p>
          </div>

          {/* Driver selector */}
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-xs text-gray-500 uppercase tracking-wider">
              Driver
            </span>
            <select
              value={driver}
              onChange={e => { setDriver(e.target.value); fetchCompare(e.target.value) }}
              className="bg-f1card border border-f1border text-white text-sm 
                         rounded px-3 py-1.5 focus:outline-none focus:border-f1red"
            >
              {DRIVERS.map(d => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {loading && (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="w-8 h-8 border-2 border-f1red border-t-transparent
                            rounded-full animate-spin mx-auto mb-3" />
            <p className="text-gray-400 text-sm">Running counterfactual analysis...</p>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-900/20 border border-red-800 rounded-lg p-4 text-red-400">
          {error}
        </div>
      )}

      {!loading && !error && result && (
        <>
          {/* Verdict banner */}
          <div className={`rounded-lg p-5 mb-6 border ${
            Math.abs(result.time_delta) < 2
              ? 'bg-green-900/20 border-green-800'
              : deltaPositive
              ? 'bg-red-900/20 border-red-800'
              : 'bg-green-900/20 border-green-800'
          }`}>
            <div className="flex items-start gap-4">
              <div className={`text-3xl font-black ${
                Math.abs(result.time_delta) < 2
                  ? 'text-green-400'
                  : deltaPositive ? 'text-red-400' : 'text-green-400'
              }`}>
                {deltaPositive ? '+' : ''}{result.time_delta.toFixed(1)}s
              </div>
              <div>
                <div className="font-semibold mb-1">
                  {deltaPositive ? 'Suboptimal strategy' : 'Outperformed model'}
                </div>
                <div className="text-sm text-gray-400">{result.verdict}</div>
              </div>
            </div>
          </div>

          {/* Time comparison */}
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="bg-f1card border border-f1border rounded-lg p-5">
              <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                Actual race time
              </div>
              <div className="text-2xl font-bold">{result.actual_time_str}</div>
              <div className="text-xs text-gray-500 mt-1">
                {result.num_actual_stops} pit stop{result.num_actual_stops !== 1 ? 's' : ''}
              </div>
            </div>
            <div className="bg-f1card border border-f1red/30 rounded-lg p-5">
              <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                Optimal race time
              </div>
              <div className="text-2xl font-bold text-f1red">
                {result.optimal_time_str}
              </div>
              <div className="text-xs text-gray-500 mt-1">
                {result.num_optimal_stops} pit stop{result.num_optimal_stops !== 1 ? 's' : ''}
              </div>
            </div>
          </div>

          {/* Strategy comparison visual */}
          <div className="bg-f1card border border-f1border rounded-lg p-6 mb-6">
            <h2 className="text-sm uppercase tracking-widest text-gray-500 mb-6">
              Strategy comparison
            </h2>

            {/* Actual */}
            <div className="mb-6">
              <div className="text-xs text-gray-500 mb-2 uppercase tracking-wider">
                Actual — {result.driver}
              </div>
              <StintBar
                stints={result.actual_strategy}
                totalLaps={Math.max(
                  result.actual_strategy[result.actual_strategy.length - 1]?.end_lap || 1,
                  result.optimal_strategy[result.optimal_strategy.length - 1]?.end_lap || 1
                )}
              />
            </div>

            {/* Optimal */}
            <div>
              <div className="text-xs text-gray-500 mb-2 uppercase tracking-wider">
                Optimal — model recommendation
              </div>
              <StintBar
                stints={result.optimal_strategy}
                totalLaps={Math.max(
                  result.actual_strategy[result.actual_strategy.length - 1]?.end_lap || 1,
                  result.optimal_strategy[result.optimal_strategy.length - 1]?.end_lap || 1
                )}
              />
            </div>
          </div>

          {/* Pit stop analysis */}
          <div className="bg-f1card border border-f1border rounded-lg p-6">
            <h2 className="text-sm uppercase tracking-widest text-gray-500 mb-4">
              Pit stop analysis
            </h2>
            <div className="space-y-3">
              {result.pit_analysis.map((p, i) => (
                <div
                  key={i}
                  className={`flex items-center gap-4 p-3 rounded-lg border ${
                    p.assessment === 'optimal timing'
                      ? 'bg-green-900/10 border-green-900'
                      : 'bg-red-900/10 border-red-900'
                  }`}
                >
                  <div className={`w-2 h-2 rounded-full flex-shrink-0 ${
                    p.assessment === 'optimal timing'
                      ? 'bg-green-400' : 'bg-red-400'
                  }`} />
                  <div className="flex-1">
                    <div className="text-sm font-medium">
                      Lap {p.lap} — {p.from_compound} → {p.to_compound}
                    </div>
                    <div className={`text-xs mt-0.5 ${
                      p.assessment === 'optimal timing'
                        ? 'text-green-400' : 'text-red-400'
                    }`}>
                      {p.assessment}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <span className={`text-xs px-2 py-0.5 rounded-full border
                      ${COMPOUND_BG[p.from_compound] || 'border-gray-700 text-gray-400'}`}>
                      {p.from_compound}
                    </span>
                    <span className="text-gray-500 text-xs">→</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full border
                      ${COMPOUND_BG[p.to_compound] || 'border-gray-700 text-gray-400'}`}>
                      {p.to_compound}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  )
}

function StintBar({ stints, totalLaps }: { stints: Stint[], totalLaps: number }) {
  return (
    <div className="space-y-2">
      <div className="flex rounded-full overflow-hidden h-7 gap-0.5">
        {stints.map((stint, i) => (
          <div
            key={i}
            className="flex items-center justify-center text-xs font-bold
                       transition-all hover:opacity-80"
            style={{
              width: `${(stint.laps / totalLaps) * 100}%`,
              backgroundColor: COMPOUND_COLOR[stint.compound] || '#888',
              color: stint.compound === 'MEDIUM' || stint.compound === 'HARD'
                ? '#000' : '#fff',
            }}
            title={`${stint.compound} · Laps ${stint.start_lap}–${stint.end_lap}`}
          >
            {stint.laps > 4 ? stint.compound[0] : ''}
          </div>
        ))}
      </div>
      <div className="flex gap-3">
        {stints.map((stint, i) => (
          <div key={i} className="text-xs text-gray-500">
            <span style={{ color: COMPOUND_COLOR[stint.compound] }}>
              {stint.compound}
            </span>
            {' '}L{stint.start_lap}–{stint.end_lap}
          </div>
        ))}
      </div>
    </div>
  )
}