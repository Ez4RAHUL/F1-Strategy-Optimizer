import pickle
import numpy as np
import pandas as pd
import fastf1
from pathlib import Path

MODEL_PATH = Path(__file__).parent / "race_predictor.pkl"
META_PATH  = Path(__file__).parent / "predictor_meta.pkl"


def load_predictor():
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    with open(META_PATH, 'rb') as f:
        meta = pickle.load(f)
    return model, meta


def predict_race(event: str, qualifying_order: list) -> list:
    """
    Predict finishing positions for a race given qualifying order.

    qualifying_order: list of dicts like:
    [{'driver': 'VER', 'team': 'Red Bull Racing', 'quali_pos': 1}, ...]

    Returns list of predictions sorted by predicted finish.
    """
    model, meta = load_predictor()

    # Reverse lookup maps
    driver_to_code = {v: k for k, v in meta['driver_map'].items()}
    team_to_code   = {v: k for k, v in meta['team_map'].items()}
    track_to_code  = {v: k for k, v in meta['track_map'].items()}

    rows = []
    for entry in qualifying_order:
        driver = entry['driver']
        team   = entry['team']
        qpos   = entry['quali_pos']

        # Qualifying position as a feature — closer to 1 = better prediction
        driver_avg   = meta['driver_avg_finish'].get(driver, 10.0)
        team_avg     = meta['team_avg_finish'].get(team, 10.0)
        track_avg    = meta['track_driver_avg'].get(
                           (event, driver),
                           driver_avg  # fallback to overall avg if no track history
                       )

        # Blend qualifying position with historical avg
        # This is the key insight — quali tells us today's form,
        # history tells us the driver's baseline
        blended_avg = (driver_avg * 0.5) + (qpos * 0.5)

        row = {
            'driver_avg_finish': blended_avg,
            'team_avg_finish':   team_avg,
            'track_driver_avg':  track_avg,
            'driver_encoded':    driver_to_code.get(driver, -1),
            'team_encoded':      team_to_code.get(team, -1),
            'track_encoded':     track_to_code.get(event, -1),
            'avg_lap_time':      meta['avg_lap_time_global'],
            'std_lap_time':      meta['std_lap_time_global'],
            'num_stints':        meta['num_stints_global'],
        }
        rows.append(row)

    X = pd.DataFrame(rows)
    raw_preds = model.predict(X)

    # Build results
    results = []
    for i, entry in enumerate(qualifying_order):
        results.append({
            'driver':            entry['driver'],
            'team':              entry['team'],
            'quali_position':    entry['quali_pos'],
            'predicted_finish':  round(float(raw_preds[i]), 1),
        })

    # Sort by predicted finish score
    results.sort(key=lambda x: x['predicted_finish'])

    # Assign clean predicted positions 1-N
    for i, r in enumerate(results):
        r['predicted_position'] = i + 1

    return results

def predict_with_probabilities(event: str, qualifying_order: list,
                                n_simulations: int = 1000) -> list:
    model, meta = load_predictor()

    driver_to_code = {v: k for k, v in meta['driver_map'].items()}
    team_to_code   = {v: k for k, v in meta['team_map'].items()}
    track_to_code  = {v: k for k, v in meta['track_map'].items()}

    n_drivers = len(qualifying_order)

    # Deduplicate qualifying order by driver — keep first occurrence
    seen = set()
    clean_qualifying = []
    for entry in qualifying_order:
        if entry['driver'] not in seen:
            seen.add(entry['driver'])
            clean_qualifying.append(entry)

    n_drivers = len(clean_qualifying)
    drivers = [e['driver'] for e in clean_qualifying]

    # Build feature rows
    rows = []
    for entry in clean_qualifying:
        driver = entry['driver']
        team   = entry['team']
        qpos   = entry['quali_pos']

        career_avg       = meta['driver_avg_finish'].get(driver, 10.0)
        team_career_avg  = meta['team_avg_finish'].get(team, 10.0)
        track_avg        = meta['track_driver_avg'].get((event, driver), career_avg)
        current_avg      = meta.get('current_season_avg', {}).get(driver, career_avg)
        recent_avg       = meta.get('recent_3race_avg', {}).get(driver, career_avg)
        team_current     = meta.get('team_current_avg', {}).get(team, team_career_avg)

        rows.append({
            'quali_position':     qpos,
            'current_season_avg': current_avg,
            'recent_3race_avg':   recent_avg,
            'driver_career_avg':  career_avg,
            'team_current_avg':   team_current,
            'team_career_avg':    team_career_avg,
            'track_driver_avg':   track_avg,
            'driver_encoded':     driver_to_code.get(driver, -1),
            'team_encoded':       team_to_code.get(team, -1),
            'track_encoded':      track_to_code.get(event, -1),
        })

    X = pd.DataFrame(rows)
    base_preds = model.predict(X)  # exactly n_drivers predictions

    # Monte Carlo simulation
    position_counts = {d: np.zeros(n_drivers + 1) for d in drivers}

    for _ in range(n_simulations):
        noise = np.random.normal(0, 2.5, size=n_drivers)
        perturbed = base_preds + noise
        ranked = sorted(zip(drivers, perturbed), key=lambda x: x[1])
        for pos, (driver, _) in enumerate(ranked, start=1):
            position_counts[driver][pos] += 1

    # Build results — exactly one entry per driver
    results = []
    for entry in clean_qualifying:
        driver = entry['driver']
        counts = position_counts[driver]
        probs  = counts / n_simulations
        most_likely_pos = int(np.argmax(probs[1:]) + 1)

        results.append({
            'driver':             driver,
            'team':               entry['team'],
            'quali_position':     entry['quali_pos'],
            'predicted_position': most_likely_pos,
            'win_probability':    round(float(probs[1]) * 100, 1),
            'top3_probability':   round(float(probs[1:4].sum()) * 100, 1),
            'top5_probability':   round(float(probs[1:6].sum()) * 100, 1),
            'position_probs':     {
                f'P{p}': round(float(probs[p]), 3)
                for p in range(1, 6)
            },
        })

    # Sort and assign clean positions 1-22
    results.sort(key=lambda x: x['predicted_position'])
    for i, r in enumerate(results):
        r['predicted_position'] = i + 1

    return results


def get_qualifying_order(year: int, round_number: int) -> list:
    """
    Auto-fetch real qualifying results from FastF1.
    Run this after qualifying on Saturday.
    """
    session = fastf1.get_session(year, round_number, 'Q')
    session.load()

    quali_results = session.results[['Abbreviation', 'TeamName', 'Position']]\
                           .dropna(subset=['Position'])\
                           .sort_values('Position')

    qualifying_order = []
    for _, row in quali_results.iterrows():
        qualifying_order.append({
            'driver':    row['Abbreviation'],
            'team':      row['TeamName'],
            'quali_pos': int(row['Position'])
        })

    return qualifying_order