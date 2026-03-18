from data_pipeline.fetch import fetch_race_session
from data_pipeline.store import save_to_parquet
from data_pipeline.clean import clean_laps

# Fetch
laps = fetch_race_session(2024, 1)

# Clean
cleaned = clean_laps(laps)

# Check what we removed
print("\nBefore cleaning:")
print(f"  Total laps: {len(laps)}")
print(f"  Lap time range: {laps['LapTimeSeconds'].min():.1f}s — {laps['LapTimeSeconds'].max():.1f}s")

print("\nAfter cleaning:")
print(f"  Total laps: {len(cleaned)}")
print(f"  Lap time range: {cleaned['LapTimeSeconds'].min():.1f}s — {cleaned['LapTimeSeconds'].max():.1f}s")

# Show compound breakdown
print("\nLaps per compound:")
print(cleaned['Compound'].value_counts())

# Save cleaned version
save_to_parquet(cleaned, "2024_round1_bahrain_clean.parquet")
print("\nDone!")