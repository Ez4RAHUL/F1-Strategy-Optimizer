import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 30000,
})

export interface RaceEvent {
  round_number: number
  event_name: string
  event_date: string
  country: string
  status: 'upcoming' | 'completed' | 'live'
}

export interface SeasonResponse {
  year: number
  races: RaceEvent[]
}

export interface DriverPrediction {
  driver: string
  team: string
  quali_position: number
  predicted_position: number
  win_probability: number
  top3_probability: number
  top5_probability: number
  position_probs: Record<string, number>
}

export interface PredictionResponse {
  event: string
  year: number
  predictions: DriverPrediction[]
}

export interface Stint {
  compound: string
  start_lap: number
  end_lap: number
  laps: number
}

export interface StrategyResponse {
  event: string
  total_laps: number
  optimal_time: number
  optimal_time_str: string
  num_pit_stops: number
  stints: Stint[]
  pit_stops: Array<{ lap: number; action: string }>
}

export interface CompareResponse {
  driver: string
  event: string
  year: number
  actual_strategy: Stint[]
  optimal_strategy: Stint[]
  actual_time: number
  actual_time_str: string
  optimal_time: number
  optimal_time_str: string
  time_delta: number
  time_delta_str: string
  num_actual_stops: number
  num_optimal_stops: number
  pit_analysis: Array<{
    lap: number
    from_compound: string
    to_compound: string
    assessment: string
  }>
  verdict: string
}

export const f1Api = {
  getSeason: (year: number) =>
    api.get<SeasonResponse>(`/season/${year}`),

  getPredictions: (year: number, round: number) =>
    api.get<PredictionResponse>(`/races/${year}/${round}/predict`),

  getStrategy: (year: number, round: number, compound = 'SOFT') =>
    api.get<StrategyResponse>(`/races/${year}/${round}/strategy?compound=${compound}`),

  compareStrategy: (year: number, round: number, driver: string) =>
    api.get<CompareResponse>(`/races/${year}/${round}/compare/${driver}`),
}