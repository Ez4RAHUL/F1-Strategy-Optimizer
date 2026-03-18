from optimizer.strategy import optimize_strategy

# Test on Bahrain 2024 — 57 laps
result = optimize_strategy(
    event="Bahrain Grand Prix",
    total_laps=57,
    starting_compound='SOFT'
)

if 'error' in result:
    print("Error:", result['error'])
else:
    print(f"Event: {result['event']}")
    print(f"Optimal total time: {result['optimal_time_str']}")
    print(f"Number of pit stops: {result['num_pit_stops']}")
    
    print("\nStint breakdown:")
    for i, stint in enumerate(result['stints']):
        print(f"  Stint {i+1}: {stint['compound']} | "
              f"Laps {stint['start_lap']}–{stint['end_lap']} "
              f"({stint['laps']} laps)")
    
    print("\nPit stops:")
    for p in result['pit_stops']:
        print(f"  Lap {p['lap']}: {p['action']}")