from data_pipeline.fetch import fetch_race_session
from data_pipeline.clean import clean_laps
from data_pipeline.store import save_to_parquet
import fastf1
import pandas as pd
from datetime import datetime

# 2024 + 2025 as base, 2026 as live season
BASE_YEARS = [2024, 2025]
LIVE_YEAR = 2026
all_cleaned = []

# Fetch base seasons
for year in BASE_YEARS:
    schedule = fastf1.get_event_schedule(year, include_testing=False)
    for _, event in schedule.iterrows():
        round_num = int(event['RoundNumber'])
        event_name = event['EventName']
        try:
            laps = fetch_race_session(year, round_num)
            cleaned = clean_laps(laps)
            all_cleaned.append(cleaned)
            print(f"✅ {year} R{round_num} {event_name} — {len(cleaned)} laps")
        except Exception as e:
            print(f"❌ {year} R{round_num} {event_name} — skipped: {e}")

# Fetch completed 2026 races only
print(f"\nFetching completed 2026 races...")
schedule_2026 = fastf1.get_event_schedule(LIVE_YEAR, include_testing=False)
today = datetime.now()

for _, event in schedule_2026.iterrows():
    event_date = pd.Timestamp(event['EventDate'])
    if event_date > pd.Timestamp(today):
        print(f"⏭ Skipping future race: {event['EventName']}")
        continue

    round_num = int(event['RoundNumber'])
    event_name = event['EventName']
    try:
        laps = fetch_race_session(LIVE_YEAR, round_num)
        cleaned = clean_laps(laps)
        all_cleaned.append(cleaned)
        print(f"✅ 2026 R{round_num} {event_name} — {len(cleaned)} laps")
    except Exception as e:
        print(f"❌ 2026 R{round_num} {event_name} — skipped: {e}")

# Combine
full_dataset = pd.concat(all_cleaned, ignore_index=True)
print(f"\nTotal laps collected: {len(full_dataset)}")
print(f"Seasons: {sorted(full_dataset['Year'].unique())}")
save_to_parquet(full_dataset, "master_dataset.parquet")
print("Master dataset saved!")