import numpy as np
from itertools import product
from models.tire_degradation import load_models, predict_lap_time

# Constants
PIT_STOP_TIME_LOSS = 22.0   # seconds lost in pit lane (average)
MIN_STINT_LENGTH = 5         # can't pit before 5 laps on a tire
MAX_TIRE_AGE = 50            # hard cap on tire life

COMPOUNDS = ['SOFT', 'MEDIUM', 'HARD']

COMPOUND_MAX_LIFE = {
    'SOFT': 25,
    'MEDIUM': 35,
    'HARD': 45
}


def get_lap_time(models, event, compound, tire_age, lap_number):
    """
    Get predicted lap time. Falls back to a penalty value if model missing.
    """
    t = predict_lap_time(models, event, compound, tire_age, lap_number)
    if t is None or t < 60 or t > 200:
        return 999.0  # invalid
    return t


def optimize_strategy(event: str, total_laps: int, 
                      starting_compound: str = None) -> dict:
    """
    Find the optimal pit stop strategy for a race using Dynamic Programming.
    
    State: (lap, compound, tire_age)
    Decision at each lap: continue OR pit (choose new compound)
    Objective: minimize total race time
    
    Returns: best strategy with total time, pit stops, and stint breakdown
    """
    models = load_models()

    # DP table
    # dp[lap][compound][tire_age] = (best_total_time, previous_state, action)
    INF = float('inf')
    
    # We'll use dicts for sparse representation
    # State: (lap, compound, tire_age)
    # Value: (total_time, prev_state, action)
    
    dp = {}
    
    # --- Initialize lap 1 ---
    if starting_compound:
        start_compounds = [starting_compound]
    else:
        start_compounds = COMPOUNDS

    for compound in start_compounds:
        tire_age = 1
        lap_time = get_lap_time(models, event, compound, tire_age, 1)
        state = (1, compound, tire_age)
        dp[state] = (lap_time, None, 'start')

    # --- Fill DP lap by lap ---
    for lap in range(1, total_laps):
        next_lap = lap + 1

        # Get all states at current lap
        current_states = {s: v for s, v in dp.items() if s[0] == lap}

        for (cur_lap, compound, tire_age), (total_time, _, _) in current_states.items():
            if total_time == INF:
                continue

            # Option 1: CONTINUE on same tire
            next_tire_age = tire_age + 1
            if next_tire_age <= COMPOUND_MAX_LIFE.get(compound, MAX_TIRE_AGE):
                lap_time = get_lap_time(models, event, compound, 
                                        next_tire_age, next_lap)
                new_total = total_time + lap_time
                next_state = (next_lap, compound, next_tire_age)

                if next_state not in dp or dp[next_state][0] > new_total:
                    dp[next_state] = (new_total, 
                                      (cur_lap, compound, tire_age), 
                                      'continue')

            # Option 2: PIT → switch to a different compound
            if tire_age >= MIN_STINT_LENGTH:
                for new_compound in COMPOUNDS:
                    if new_compound == compound:
                        continue  # must change compound

                    new_tire_age = 1
                    lap_time = get_lap_time(models, event, new_compound,
                                            new_tire_age, next_lap)
                    new_total = total_time + lap_time + PIT_STOP_TIME_LOSS
                    next_state = (next_lap, new_compound, new_tire_age)

                    if next_state not in dp or dp[next_state][0] > new_total:
                        dp[next_state] = (new_total,
                                          (cur_lap, compound, tire_age),
                                          f'pit→{new_compound}')

    # --- Find best finishing state ---
    final_states = {s: v for s, v in dp.items() if s[0] == total_laps}
    if not final_states:
        return {'error': 'No valid strategy found'}

    best_state = min(final_states, key=lambda s: final_states[s][0])
    best_time = final_states[best_state][0]

    # --- Backtrack to find full strategy ---
    path = []
    state = best_state
    while state is not None:
        val = dp[state]
        path.append({
            'lap': state[0],
            'compound': state[1],
            'tire_age': state[2],
            'action': val[2],
            'cumulative_time': round(val[0], 3)
        })
        state = val[1]

    path.reverse()

    # --- Extract pit stops ---
    pit_stops = [p for p in path if p['action'].startswith('pit')]

    # --- Build stint summary ---
    stints = []
    current_stint = {'compound': path[0]['compound'], 'start_lap': 1, 'laps': 0}
    for p in path:
        if p['action'].startswith('pit'):
            current_stint['end_lap'] = p['lap'] - 1
            current_stint['laps'] = current_stint['end_lap'] - current_stint['start_lap'] + 1
            stints.append(current_stint)
            current_stint = {
                'compound': p['compound'],
                'start_lap': p['lap'],
                'laps': 0
            }
    current_stint['end_lap'] = total_laps
    current_stint['laps'] = current_stint['end_lap'] - current_stint['start_lap'] + 1
    stints.append(current_stint)

    return {
        'event': event,
        'total_laps': total_laps,
        'optimal_time': round(best_time, 3),
        'optimal_time_str': f"{int(best_time//60)}m {best_time%60:.1f}s",
        'num_pit_stops': len(pit_stops),
        'pit_stops': pit_stops,
        'stints': stints,
        'full_path': path
    }