from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from typing import List
import fastf1
import pandas as pd
import asyncio
import httpx
from datetime import datetime

from api.schemas import (
    PredictionResponse, StrategyResponse,
    CompareResponse, SeasonResponse, RaceEvent
)
from predictor.predict import predict_with_probabilities, get_qualifying_order
from optimizer.strategy import optimize_strategy
from comparator.analyze import compare_strategies
from data_pipeline.store import load_from_parquet

router = APIRouter()

# Cache dataset in memory so we don't reload on every request
_dataset = None

def get_dataset():
    global _dataset
    if _dataset is None:
        _dataset = load_from_parquet("master_dataset.parquet")
    return _dataset


# ── Season schedule ──────────────────────────────────────────────────────────

@router.get("/season/{year}", response_model=SeasonResponse)
async def get_season(year: int):
    """Get full race schedule for a season."""
    try:
        schedule = fastf1.get_event_schedule(year, include_testing=False)
        today = datetime.now()
        races = []

        for _, event in schedule.iterrows():
            event_date = pd.Timestamp(event['EventDate'])

            if event_date > pd.Timestamp(today):
                status = "upcoming"
            else:
                status = "completed"

            races.append(RaceEvent(
                round_number=int(event['RoundNumber']),
                event_name=str(event['EventName']),
                event_date=str(event_date.date()),
                country=str(event['Country']),
                status=status
            ))

        return SeasonResponse(year=year, races=races)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Pre-race prediction ───────────────────────────────────────────────────────

@router.get("/races/{year}/{round_number}/predict",
            response_model=PredictionResponse)
async def predict_race_outcome(year: int, round_number: int):
    """
    Pre-race predictions based on qualifying results.
    Call this after qualifying on Saturday.
    """
    try:
        # Fetch real qualifying order
        qualifying = get_qualifying_order(year, round_number)

        # Get event name
        session = fastf1.get_session(year, round_number, 'Q')
        event_name = session.event['EventName']

        # Run predictions
        predictions = predict_with_probabilities(event_name, qualifying)

        return PredictionResponse(
            event=event_name,
            year=year,
            predictions=predictions
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Strategy optimizer ────────────────────────────────────────────────────────
# Lap counts per circuit (standard values)
CIRCUIT_LAPS = {
    "Bahrain Grand Prix": 57,
    "Saudi Arabian Grand Prix": 50,
    "Australian Grand Prix": 58,
    "Japanese Grand Prix": 53,
    "Chinese Grand Prix": 56,
    "Miami Grand Prix": 57,
    "Emilia Romagna Grand Prix": 63,
    "Monaco Grand Prix": 78,
    "Canadian Grand Prix": 70,
    "Spanish Grand Prix": 66,
    "Austrian Grand Prix": 71,
    "British Grand Prix": 52,
    "Hungarian Grand Prix": 70,
    "Belgian Grand Prix": 44,
    "Dutch Grand Prix": 72,
    "Italian Grand Prix": 53,
    "Azerbaijan Grand Prix": 51,
    "Singapore Grand Prix": 62,
    "United States Grand Prix": 56,
    "Mexico City Grand Prix": 71,
    "São Paulo Grand Prix": 71,
    "Las Vegas Grand Prix": 50,
    "Qatar Grand Prix": 57,
    "Abu Dhabi Grand Prix": 58,
}

@router.get("/races/{year}/{round_number}/strategy",
            response_model=StrategyResponse)
async def get_optimal_strategy(year: int, round_number: int,
                                compound: str = "SOFT"):
    try:
        session = fastf1.get_session(year, round_number, 'R')
        event_name = session.event['EventName']

        # Try to get actual total laps from dataset first
        df = get_dataset()
        race_data = df[
            (df['EventName'] == event_name) &
            (df['Year'] == year)
        ]

        if not race_data.empty:
            total_laps = int(race_data['LapNumber'].max())
        else:
            # Fall back to circuit lap count map
            total_laps = CIRCUIT_LAPS.get(event_name, 57)

        result = optimize_strategy(
            event=event_name,
            total_laps=total_laps,
            starting_compound=compound.upper()
        )

        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Counterfactual comparator ─────────────────────────────────────────────────

@router.get("/races/{year}/{round_number}/compare/{driver}",
            response_model=CompareResponse)
async def compare_driver_strategy(year: int, round_number: int, driver: str):
    """
    Compare a driver's actual strategy vs optimal.
    """
    try:
        df = get_dataset()
        session = fastf1.get_session(year, round_number, 'R')
        event_name = session.event['EventName']

        result = compare_strategies(
            df=df,
            event=event_name,
            year=year,
            driver=driver.upper()
        )

        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Live race WebSocket ───────────────────────────────────────────────────────

@router.websocket("/ws/live/{year}/{round_number}")
async def live_race_updates(websocket: WebSocket, year: int, round_number: int):
    """
    WebSocket endpoint for live race updates.
    Polls OpenF1 API every 30 seconds and pushes lap data to frontend.
    """
    await websocket.accept()

    try:
        while True:
            # Fetch latest lap data from OpenF1
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.openf1.org/v1/laps",
                    params={
                        "session_key": "latest",
                        "driver_number": "all"
                    },
                    timeout=10.0
                )

                if response.status_code == 200:
                    data = response.json()

                    # Send latest lap update to frontend
                    await websocket.send_json({
                        "type": "lap_update",
                        "data": data[-20:] if len(data) > 20 else data,
                        "timestamp": datetime.now().isoformat()
                    })

            # Wait 30 seconds before next poll
            await asyncio.sleep(30)

    except WebSocketDisconnect:
        print(f"Client disconnected from live feed")
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})
        await websocket.close()


@router.get("/season/{year}/leaderboard")
async def get_season_leaderboard(year: int):
    """
    For every completed race in the season, compute strategy
    efficiency for all drivers. Returns season-long summary.
    """
    try:
        df = get_dataset()
        schedule = fastf1.get_event_schedule(year, include_testing=False)
        today = datetime.now()

        leaderboard = []
        race_summaries = []

        for _, event in schedule.iterrows():
            event_date = pd.Timestamp(event['EventDate'])
            if event_date > pd.Timestamp(today):
                continue

            event_name = str(event['EventName'])
            round_num  = int(event['RoundNumber'])

            # Get all drivers who raced
            race_data = df[
                (df['EventName'] == event_name) &
                (df['Year'] == year)
            ]
            if race_data.empty:
                continue

            drivers = race_data['Driver'].unique()
            race_results = []

            for driver in drivers:
                try:
                    result = compare_strategies(
                        df=df,
                        event=event_name,
                        year=year,
                        driver=str(driver)
                    )
                    if 'error' not in result:
                        race_results.append({
                            'driver':       driver,
                            'team':         str(race_data[
                                race_data['Driver'] == driver
                            ]['Team'].iloc[0]),
                            'time_delta':   result['time_delta'],
                            'num_stops':    result['num_actual_stops'],
                            'optimal_stops': result['num_optimal_stops'],
                            'verdict':      result['verdict'],
                        })
                except Exception:
                    continue

            if race_results:
                # Best strategy = closest to optimal (lowest delta)
                best = min(race_results, key=lambda x: abs(x['time_delta']))
                race_summaries.append({
                    'round_number': round_num,
                    'event_name':   event_name,
                    'results':      race_results,
                    'best_driver':  best['driver'],
                    'best_team':    best['team'],
                    'best_delta':   round(best['time_delta'], 2),
                })

        # Aggregate by team across season
        team_stats: dict = {}
        driver_stats: dict = {}

        for race in race_summaries:
            for r in race['results']:
                team   = r['team']
                driver = r['driver']
                delta  = r['time_delta']

                # Team stats
                if team not in team_stats:
                    team_stats[team] = {
                        'team': team,
                        'races': 0,
                        'total_delta': 0.0,
                        'optimal_count': 0
                    }
                team_stats[team]['races']       += 1
                team_stats[team]['total_delta'] += delta
                if abs(delta) < 5:
                    team_stats[team]['optimal_count'] += 1

                # Driver stats
                if driver not in driver_stats:
                    driver_stats[driver] = {
                        'driver': driver,
                        'team':   team,
                        'races':  0,
                        'total_delta': 0.0,
                        'best_delta': float('inf'),
                    }
                driver_stats[driver]['races']       += 1
                driver_stats[driver]['total_delta'] += delta
                driver_stats[driver]['best_delta']   = min(
                    driver_stats[driver]['best_delta'], abs(delta)
                )

        # Compute averages
        for t in team_stats.values():
            t['avg_delta']       = round(t['total_delta'] / t['races'], 2)
            t['efficiency_pct']  = round(
                (t['optimal_count'] / t['races']) * 100, 1
            )

        for d in driver_stats.values():
            d['avg_delta'] = round(d['total_delta'] / d['races'], 2)
            if d['best_delta'] == float('inf'):
                d['best_delta'] = 0.0

        # Sort teams by avg delta (closest to 0 = best strategy)
        teams_sorted = sorted(
            team_stats.values(),
            key=lambda x: abs(x['avg_delta'])
        )

        # Sort drivers by avg delta
        drivers_sorted = sorted(
            driver_stats.values(),
            key=lambda x: abs(x['avg_delta'])
        )

        return {
            'year':          year,
            'races_analyzed': len(race_summaries),
            'team_standings': teams_sorted,
            'driver_standings': drivers_sorted,
            'race_summaries': race_summaries,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))