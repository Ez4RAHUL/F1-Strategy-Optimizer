import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def save_to_parquet(df: pd.DataFrame, filename: str):
    """
    Save a DataFrame to a Parquet file in the data/ folder.
    """
    path = DATA_DIR / filename
    df.to_parquet(path, index=False)
    print(f"Saved {len(df)} rows to {path}")

def load_from_parquet(filename: str) -> pd.DataFrame:
    """
    Load a saved Parquet file back into a DataFrame.
    """
    path = DATA_DIR / filename
    return pd.read_parquet(path)