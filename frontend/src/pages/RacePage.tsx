import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { f1Api } from '../utils/api'
import type { DriverPrediction } from '../utils/api'

const TEAM_COLORS: Record<string, string> = {
  'Mercedes': '#00D2BE',
  'Red Bull Racing': '#3671C6',
  'Ferrari': '#E8002D',
  'McLaren': '#FF8000',
  'Aston Martin': '#358C75',
  'Alpine': '#FF87BC',
  'Williams': '#64C4FF',
  'Racing Bulls': '#6692FF',
  'Haas F1 Team': '#B6BABD',
  'Audi': '#E5E5E5',
  'Cadillac': '#C8A2C8',
}

const COMPOUND_COLOR: Record<string, string> = {
  'SOFT': '#E8002D',
  'MEDIUM': '#FFF200',
  'HARD': '#FFFFFF',
  'INTERMEDIATE': '#39B54A',
  'WET': '#0067FF',
}

export default function RacePage() {
  const { year, round } = useParams()
  const [predictions, setPredictions] = useState<DriverPrediction[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [eventName, setEventName] = useState('')

  useEffect(() => {
    if (!year || !round) return
    setLoading(true)
    f1Api.getPredictions(Number(year), Number(round))
      .then(res => {
        setPredictions(res.data.predictions)
        setEventName(res.data.event)
      })
      .catch(() => setError('Failed to load predictions. Make sure qualifying data is available.'))
      .finally(() => setLoading(false))
  }, [year, round])

  if (loading) return (
    <div className="flex items-center justify-center h-96">
      <div className="text-center">
        <div className="w-8 h-8 border-2 border-f1red border-t-transparent 
                        rounded-full animate-spin mx-auto mb-3" />
        <p className="text-gray-400 text-sm">Running predictions...</p>
      </div>
    </div>
  )

  if (error) return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      <div className="bg-red-900/20 border border-red-800 rounded-lg p-4 text-red-400">
        {error}
      </div>
    </div>
  )

  const leader = predictions[0]

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-1 h-5 bg-f1red rounded-full" />
          <span className="text-f1red text-sm font-medium uppercase tracking-widest">
            Pre-race prediction
          </span>
        </div>
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-3xl font-bold">{eventName}</h1>
            <p className="text-gray-400 mt-1 text-sm">
              {year} · Round {round} · Based on qualifying + historical data
            </p>
          </div>
          <Link
            to={`/compare/${year}/${round}`}
            className="text-sm px-4 py-2 border border-f1border rounded 
                       hover:border-f1red transition-colors text-gray-300"
          >
            View Strategy Compare →
          </Link>
        </div>
      </div>

      {/* Top 3 podium cards */}
      {predictions.length >= 3 && (
        <div className="grid grid-cols-3 gap-4 mb-8">
          {predictions.slice(0, 3).map((p, i) => (
            <div
              key={p.driver}
              className={`bg-f1card border rounded-lg p-5 relative overflow-hidden
                ${i === 0 ? 'border-f1red' : 'border-f1border'}`}
            >
              <div className="absolute top-0 left-0 w-1 h-full"
                style={{ backgroundColor: TEAM_COLORS[p.team] || '#888' }} />
              <div className="pl-3">
                <div className="text-4xl font-black text-gray-700 mb-2">
                  P{i + 1}
                </div>
                <div className="text-xl font-bold mb-1">{p.driver}</div>
                <div className="text-xs text-gray-400 mb-4">{p.team}</div>
                <div className="space-y-1">
                  <ProbRow label="Win" value={p.win_probability} color="#E8002D" />
                  <ProbRow label="Top 3" value={p.top3_probability} color="#F59E0B" />
                  <ProbRow label="Top 5" value={p.top5_probability} color="#6B7280" />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Full grid */}
      <div className="bg-f1card border border-f1border rounded-lg overflow-hidden">
        <div className="grid grid-cols-12 text-xs uppercase tracking-widest 
                        text-gray-500 px-4 py-3 border-b border-f1border">
          <div className="col-span-1">Pos</div>
          <div className="col-span-1">Grid</div>
          <div className="col-span-2">Driver</div>
          <div className="col-span-3">Team</div>
          <div className="col-span-2">Win %</div>
          <div className="col-span-2">Top 3 %</div>
          <div className="col-span-1">Top 5 %</div>
        </div>

        {predictions.map((p, i) => (
          <div
            key={p.driver}
            className={`grid grid-cols-12 px-4 py-3 text-sm items-center
              border-b border-f1border last:border-0
              hover:bg-white/5 transition-colors
              ${i === 0 ? 'bg-f1red/5' : ''}`}
          >
            <div className="col-span-1 font-bold text-gray-300">
              P{p.predicted_position}
            </div>
            <div className="col-span-1 text-gray-500 text-xs">
              P{p.quali_position}
            </div>
            <div className="col-span-2 font-semibold">{p.driver}</div>
            <div className="col-span-3 flex items-center gap-2">
              <div
                className="w-2 h-2 rounded-full flex-shrink-0"
                style={{ backgroundColor: TEAM_COLORS[p.team] || '#888' }}
              />
              <span className="text-gray-400 text-xs truncate">{p.team}</span>
            </div>
            <div className="col-span-2">
              <MiniBar value={p.win_probability} max={100} color="#E8002D" />
            </div>
            <div className="col-span-2">
              <MiniBar value={p.top3_probability} max={100} color="#F59E0B" />
            </div>
            <div className="col-span-1 text-xs text-gray-400">
              {p.top5_probability.toFixed(0)}%
            </div>
          </div>
        ))}
      </div>

      {/* Disclaimer */}
      <p className="text-xs text-gray-600 mt-4 text-center">
        Predictions based on qualifying position, 2024–2026 historical data,
        and Monte Carlo simulation (1000 runs)
      </p>
    </div>
  )
}

function ProbRow({
  label, value, color
}: { label: string; value: number; color: string }) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-gray-500 w-10">{label}</span>
      <div className="flex-1 bg-gray-800 rounded-full h-1.5">
        <div
          className="h-1.5 rounded-full transition-all"
          style={{ width: `${Math.min(value, 100)}%`, backgroundColor: color }}
        />
      </div>
      <span className="text-xs font-medium w-10 text-right">
        {value.toFixed(1)}%
      </span>
    </div>
  )
}

function MiniBar({
  value, max, color
}: { value: number; max: number; color: string }) {
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 bg-gray-800 rounded-full h-1">
        <div
          className="h-1 rounded-full"
          style={{
            width: `${Math.min((value / max) * 100, 100)}%`,
            backgroundColor: color
          }}
        />
      </div>
      <span className="text-xs text-gray-400 w-10">{value.toFixed(1)}%</span>
    </div>
  )
}