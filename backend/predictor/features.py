import pandas as pd
import numpy as np
from datetime import datetime

CURRENT_YEAR = datetime.now().year  # automatically 2026 right now

FEATURE_COLS = [
    'quali_position',          # strongest signal — today's performance
    'current_season_avg',      # current season form (2026)
    'recent_3race_avg',        # last 3 races form
    'driver_career_avg',       # career baseline (low weight)
    'team_current_avg',        # team's current season pace
    'team_career_avg',         # team career baseline
    'track_driver_avg',        # track-specific history
    'driver_encoded',
    'team_encoded',
    'track_encoded',
]

TARGET_COL = 'finishing_position'


def build_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build features with strong recency bias.
    Current season qualifying + form matters most.
    """
    # One row per driver per race
    race_df = df.groupby(
        ['Year', 'EventName', 'Driver', 'Team', 'RoundNumber']
    ).agg(
        finishing_position=('Position', 'last'),
        avg_lap_time=('LapTimeSeconds', 'mean'),
        total_laps=('LapNumber', 'max'),
        num_stints=('Stint', 'max'),
    ).reset_index()

    race_df = race_df.dropna(subset=['finishing_position'])
    race_df['finishing_position'] = race_df['finishing_position'].astype(int)
    race_df = race_df.sort_values(['Driver', 'Year', 'RoundNumber'])

    # --- Feature: career avg finish (all time, low weight) ---
    career_avg = race_df.groupby('Driver')['finishing_position'].mean()
    race_df['driver_career_avg'] = race_df['Driver'].map(career_avg)

    # --- Feature: current season avg (ONLY current year races) ---
    current_season = race_df[race_df['Year'] == CURRENT_YEAR]
    current_avg = current_season.groupby('Driver')['finishing_position'].mean()
    race_df['current_season_avg'] = race_df['Driver'].map(current_avg)
    # Fill new drivers with their career avg
    race_df['current_season_avg'] = race_df['current_season_avg'].fillna(
        race_df['driver_career_avg']
    )

    # --- Feature: last 3 races rolling avg ---
    race_df['recent_3race_avg'] = race_df.groupby('Driver')[
        'finishing_position'
    ].transform(lambda x: x.shift(1).rolling(3, min_periods=1).mean())
    race_df['recent_3race_avg'] = race_df['recent_3race_avg'].fillna(
        race_df['driver_career_avg']
    )

    # --- Feature: team current season avg ---
    team_current = race_df[race_df['Year'] == CURRENT_YEAR].groupby(
        'Team')['finishing_position'].mean()
    race_df['team_current_avg'] = race_df['Team'].map(team_current)
    race_df['team_career_avg'] = race_df.groupby('Team')[
        'finishing_position'
    ].transform('mean')
    race_df['team_current_avg'] = race_df['team_current_avg'].fillna(
        race_df['team_career_avg']
    )

    # --- Feature: track + driver historical avg ---
    track_driver_avg = race_df.groupby(
        ['EventName', 'Driver'])['finishing_position'].mean()
    race_df['track_driver_avg'] = race_df.set_index(
        ['EventName', 'Driver']
    ).index.map(track_driver_avg)
    race_df['track_driver_avg'] = race_df['track_driver_avg'].fillna(
        race_df['driver_career_avg']
    )

    # --- Encodings ---
    race_df['driver_encoded'] = pd.Categorical(race_df['Driver']).codes
    race_df['team_encoded']   = pd.Categorical(race_df['Team']).codes
    race_df['track_encoded']  = pd.Categorical(race_df['EventName']).codes

    # --- Quali position placeholder (filled at inference time) ---
    # During training we use finishing position as a proxy for quali
    # At inference we replace this with real quali data
    race_df['quali_position'] = race_df['finishing_position']

    race_df = race_df.fillna(race_df.mean(numeric_only=True))
    return race_df