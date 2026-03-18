import pandas as pd
from models.tire_degradation import load_models, predict_lap_time
from optimizer.strategy import optimize_strategy, PIT_STOP_TIME_LOSS, get_lap_time

def get_actual_strategy(df: pd.DataFrame, event: str, 
                        year: int, driver: str) -> dict:
    """
    Extract the actual strategy a driver used from race data.
    Returns stint breakdown and pit laps.
    """
    race = df[
        (df['EventName'] == event) & 
        (df['Year'] == year) & 
        (df['Driver'] == driver)
    ].sort_values('LapNumber').reset_index(drop=True)

    if race.empty:
        return {'error': f'No data for {driver} at {event} {year}'}

    # Find pit laps (where tire compound changes)
    pit_laps = []
    stints = []
    current_compound = race.iloc[0]['Compound']
    stint_start = int(race.iloc[0]['LapNumber'])

    for _, row in race.iterrows():
        if row['Compound'] != current_compound:
            pit_laps.append({
                'lap': int(row['LapNumber']),
                'from': current_compound,
                'to': row['Compound']
            })
            stints.append({
                'compound': current_compound,
                'start_lap': stint_start,
                'end_lap': int(row['LapNumber']) - 1,
                'laps': int(row['LapNumber']) - stint_start
            })
            current_compound = row['Compound']
            stint_start = int(row['LapNumber'])

    # Final stint
    stints.append({
        'compound': current_compound,
        'start_lap': stint_start,
        'end_lap': int(race.iloc[-1]['LapNumber']),
        'laps': int(race.iloc[-1]['LapNumber']) - stint_start + 1
    })

    return {
        'driver': driver,
        'event': event,
        'year': year,
        'total_laps': int(race.iloc[-1]['LapNumber']),
        'stints': stints,
        'pit_laps': pit_laps,
        'num_pit_stops': len(pit_laps)
    }


def simulate_strategy(stints: list, event: str, 
                      total_laps: int) -> float:
    """
    Simulate a given strategy through our degradation model.
    Returns total simulated race time.
    """
    models = load_models()
    total_time = 0.0
    pit_count = 0

    for stint in stints:
        compound = stint['compound']
        start_lap = stint['start_lap']
        end_lap = stint['end_lap']

        # Add pit stop penalty for all stints except first
        if pit_count > 0:
            total_time += PIT_STOP_TIME_LOSS

        for lap in range(start_lap, end_lap + 1):
            tire_age = lap - start_lap + 1
            lap_time = get_lap_time(models, event, compound, tire_age, lap)
            total_time += lap_time

        pit_count += 1

    return round(total_time, 3)


def compare_strategies(df: pd.DataFrame, event: str, 
                       year: int, driver: str) -> dict:
    """
    Full counterfactual analysis for a driver at a race.
    Compares their actual strategy vs the optimizer's optimal strategy.
    """
    # Step 1: Get actual strategy
    actual = get_actual_strategy(df, event, year, driver)
    if 'error' in actual:
        return actual

    total_laps = actual['total_laps']
    starting_compound = actual['stints'][0]['compound']

    # Step 2: Simulate actual strategy time
    actual_time = simulate_strategy(actual['stints'], event, total_laps)

    # Step 3: Get optimal strategy
    optimal = optimize_strategy(event, total_laps, starting_compound)
    if 'error' in optimal:
        return optimal

    optimal_time = optimal['optimal_time']

    # Step 4: Calculate delta
    delta = round(actual_time - optimal_time, 3)

    # Step 5: Analyze each pit stop decision
    pit_analysis = []
    for pit in actual['pit_laps']:
        pit_analysis.append({
            'lap': pit['lap'],
            'from_compound': pit['from'],
            'to_compound': pit['to'],
            'assessment': assess_pit_timing(
                pit['lap'], optimal['pit_stops'], total_laps
            )
        })

    return {
        'driver': driver,
        'event': event,
        'year': year,
        'actual_strategy': actual['stints'],
        'optimal_strategy': optimal['stints'],
        'actual_time': actual_time,
        'actual_time_str': f"{int(actual_time//60)}m {actual_time%60:.1f}s",
        'optimal_time': optimal_time,
        'optimal_time_str': optimal['optimal_time_str'],
        'time_delta': delta,
        'time_delta_str': f"+{delta}s slower" if delta > 0 else f"{abs(delta)}s faster",
        'num_actual_stops': actual['num_pit_stops'],
        'num_optimal_stops': optimal['num_pit_stops'],
        'pit_analysis': pit_analysis,
        'verdict': generate_verdict(delta, pit_analysis, actual, optimal)
    }


def assess_pit_timing(actual_lap: int, optimal_pits: list, 
                      total_laps: int) -> str:
    """
    Assess whether a pit stop was too early, too late, or optimal.
    """
    if not optimal_pits:
        return 'no pit recommended'

    # Find closest optimal pit lap
    optimal_laps = [p['lap'] for p in optimal_pits]
    closest = min(optimal_laps, key=lambda x: abs(x - actual_lap))
    diff = actual_lap - closest

    if abs(diff) <= 2:
        return 'optimal timing'
    elif diff > 2:
        return f'pitted {diff} laps too late'
    else:
        return f'pitted {abs(diff)} laps too early'


def generate_verdict(delta: float, pit_analysis: list,
                     actual: dict, optimal: dict) -> str:
    """
    Generate a human-readable verdict on the strategy.
    """
    if abs(delta) < 2:
        return "Strategy was near-optimal. Less than 2 seconds lost."

    lines = []

    if delta > 0:
        lines.append(f"Suboptimal strategy cost {delta:.1f} seconds.")
    else:
        lines.append(f"Strategy outperformed the model by {abs(delta):.1f}s.")

    for p in pit_analysis:
        if p['assessment'] != 'optimal timing':
            lines.append(
                f"Pit stop on lap {p['lap']} ({p['from_compound']}→"
                f"{p['to_compound']}): {p['assessment']}."
            )

    if actual['num_pit_stops'] != optimal['num_pit_stops']:
        lines.append(
            f"Used {actual['num_pit_stops']} stop(s) vs "
            f"optimal {optimal['num_pit_stops']} stop(s)."
        )

    return ' '.join(lines)