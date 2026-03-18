import pandas as pd

def clean_laps(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw lap data for use in the tire degradation model.
    Removes laps that don't represent true race pace.
    """
    cleaned = df.copy()

    # 1. Drop rows where LapTime is missing
    cleaned = cleaned.dropna(subset=['LapTimeSeconds'])

    # 2. Drop pit in/out laps (slow laps due to pit lane)
    cleaned = cleaned[cleaned['PitInTime'].isna()]
    cleaned = cleaned[cleaned['PitOutTime'].isna()]

    # 3. Drop lap 1 (chaotic, not representative)
    cleaned = cleaned[cleaned['LapNumber'] > 1]

    # 4. Drop outlier laps per driver
    # Any lap more than 110% of that driver's median is a safety car / VSC lap
    def remove_outliers(group):
        median = group['LapTimeSeconds'].median()
        return group[group['LapTimeSeconds'] <= median * 1.07]

    cleaned = cleaned.groupby('Driver', group_keys=False).apply(remove_outliers)

    # 5. Drop unknown tire compounds
    valid_compounds = ['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET']
    cleaned = cleaned[cleaned['Compound'].isin(valid_compounds)]

    # 6. Reset index
    cleaned = cleaned.reset_index(drop=True)

    print(f"Cleaned: {len(df)} → {len(cleaned)} laps ({len(df)-len(cleaned)} removed)")
    return cleaned