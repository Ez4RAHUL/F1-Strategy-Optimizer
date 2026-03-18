from data_pipeline.store import load_from_parquet
from comparator.analyze import compare_strategies

# Load dataset
df = load_from_parquet("master_dataset.parquet")

# Analyze Verstappen at Bahrain 2024
result = compare_strategies(
    df=df,
    event="Bahrain Grand Prix",
    year=2024,
    driver="VER"
)

if 'error' in result:
    print("Error:", result['error'])
else:
    print(f"Driver: {result['driver']} | {result['event']} {result['year']}")
    print(f"\nActual strategy:")
    for s in result['actual_strategy']:
        print(f"  {s['compound']} | Laps {s['start_lap']}–{s['end_lap']} ({s['laps']} laps)")

    print(f"\nOptimal strategy:")
    for s in result['optimal_strategy']:
        print(f"  {s['compound']} | Laps {s['start_lap']}–{s['end_lap']} ({s['laps']} laps)")

    print(f"\nActual time:  {result['actual_time_str']}")
    print(f"Optimal time: {result['optimal_time_str']}")
    print(f"Delta:        {result['time_delta_str']}")

    print(f"\nPit stop analysis:")
    for p in result['pit_analysis']:
        print(f"  Lap {p['lap']} {p['from_compound']}→{p['to_compound']}: {p['assessment']}")

    print(f"\nVerdict: {result['verdict']}")