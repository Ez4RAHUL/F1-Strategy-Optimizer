from predictor.predict import predict_race, predict_with_probabilities, get_qualifying_order

# Auto-fetch real qualifying — change year + round number to whatever race is next
qualifying = get_qualifying_order(year=2026, round_number=2)

print(f"Qualifying order fetched: {len(qualifying)} drivers")
for q in qualifying:
    print(f"  P{q['quali_pos']:>2} | {q['driver']} — {q['team']}")

print("\n=== Predictions with Probabilities ===")
probs = predict_with_probabilities("Bahrain Grand Prix", qualifying)
for r in probs:
    print(f"  P{r['predicted_position']:>2} | {r['driver']:<4} | "
          f"Win: {r['win_probability']:>5.1f}% | "
          f"Top3: {r['top3_probability']:>5.1f}%")

