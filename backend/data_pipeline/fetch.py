import fastf1
import pandas as pd
from pathlib import Path

# Enable FastF1 cache — speeds up repeated fetches massively
CACHE_DIR = Path(__file__).parent.parent.parent / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
fastf1.Cache.enable_cache(str(CACHE_DIR))

def fetch_race_session(year: int, round_number: int):
    """
    Fetch lap data, tire stints, and pit stops for a given race.
    Example: fetch_race_session(2024, 1) → Bahrain GP 2024
    """
    print(f"Fetching {year} Round {round_number}...")

    session = fastf1.get_session(year, round_number, 'R')
    session.load()

    # --- Lap data ---
    laps = session.laps[[ 
        'Driver', 'LapNumber', 'LapTime', 
        'Compound', 'TyreLife', 'Stint',
        'PitInTime', 'PitOutTime', 'Position',
        'Team'
    ]].copy()

    # Convert LapTime from timedelta to seconds
    laps['LapTimeSeconds'] = laps['LapTime'].dt.total_seconds()

    # Add metadata columns
    laps['Year'] = year
    laps['RoundNumber'] = round_number
    laps['EventName'] = session.event['EventName']

    print(f"Fetched {len(laps)} laps — {session.event['EventName']}")
    return laps


def fetch_season(year: int):
    """
    Fetch all races in a season.
    Returns a single combined DataFrame.
    """
    schedule = fastf1.get_event_schedule(year, include_testing=False)
    all_laps = []

    for _, event in schedule.iterrows():
        round_num = event['RoundNumber']
        try:
            laps = fetch_race_session(year, round_num)
            all_laps.append(laps)
        except Exception as e:
            print(f"Skipping round {round_num}: {e}")
            continue

    if all_laps:
        return pd.concat(all_laps, ignore_index=True)
    return pd.DataFrame()