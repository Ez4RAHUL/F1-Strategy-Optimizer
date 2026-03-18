from pydantic import BaseModel
from typing import List, Optional, Dict

class DriverPrediction(BaseModel):
    driver: str
    team: str
    quali_position: int
    predicted_position: int
    win_probability: float
    top3_probability: float
    top5_probability: float
    position_probs: Dict[str, float]

class PredictionResponse(BaseModel):
    event: str
    year: int
    predictions: List[DriverPrediction]

class Stint(BaseModel):
    compound: str
    start_lap: int
    end_lap: int
    laps: int

class PitStop(BaseModel):
    lap: int
    action: str

class StrategyResponse(BaseModel):
    event: str
    total_laps: int
    optimal_time: float
    optimal_time_str: str
    num_pit_stops: int
    stints: List[Stint]
    pit_stops: List[PitStop]

class PitAnalysis(BaseModel):
    lap: int
    from_compound: str
    to_compound: str
    assessment: str

class CompareResponse(BaseModel):
    driver: str
    event: str
    year: int
    actual_strategy: List[Stint]
    optimal_strategy: List[Stint]
    actual_time: float
    actual_time_str: str
    optimal_time: float
    optimal_time_str: str
    time_delta: float
    time_delta_str: str
    num_actual_stops: int
    num_optimal_stops: int
    pit_analysis: List[PitAnalysis]
    verdict: str

class RaceEvent(BaseModel):
    round_number: int
    event_name: str
    event_date: str
    country: str
    status: str  # "upcoming", "completed", "live"

class SeasonResponse(BaseModel):
    year: int
    races: List[RaceEvent]