import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import pickle
from pathlib import Path

MODEL_DIR = Path(__file__).parent
DATA_DIR = Path(__file__).parent.parent.parent / "data"

def train_degradation_model(df: pd.DataFrame) -> dict:
    """
    Train a tire degradation model per track + compound.
    Returns a dict of models keyed by (track, compound).
    """
    models = {}
    results = []

    groups = df.groupby(['EventName', 'Compound'])

    for (event, compound), group in groups:
        # Need at least 30 laps to fit a reliable model
        if len(group) < 30:
            continue

        group = group.dropna(subset=['TyreLife', 'LapTimeSeconds', 'LapNumber'])

        X = group[['TyreLife', 'LapNumber']].values
        y = group['LapTimeSeconds'].values

        model = LinearRegression()
        model.fit(X, y)

        y_pred = model.predict(X)
        r2 = r2_score(y, y_pred)

        models[(event, compound)] = model

        results.append({
            'EventName': event,
            'Compound': compound,
            'base_pace': round(model.intercept_, 3),
            'deg_rate': round(model.coef_[0], 4),   # TyreLife coefficient
            'fuel_effect': round(model.coef_[1], 4), # LapNumber coefficient
            'r2_score': round(r2, 4),
            'sample_size': len(group)
        })

    results_df = pd.DataFrame(results).sort_values('deg_rate', ascending=False)
    return models, results_df


def save_models(models: dict):
    path = MODEL_DIR / "degradation_models.pkl"
    with open(path, 'wb') as f:
        pickle.dump(models, f)
    print(f"Saved {len(models)} degradation models to {path}")


def load_models() -> dict:
    path = MODEL_DIR / "degradation_models.pkl"
    with open(path, 'rb') as f:
        return pickle.load(f)


def predict_lap_time(models: dict, event: str, compound: str, 
                     tire_age: int, lap_number: int) -> float:
    """
    Predict lap time given track, compound, tire age and lap number.
    """
    key = (event, compound)
    if key not in models:
        return None
    
    model = models[key]
    return round(model.predict([[tire_age, lap_number]])[0], 3)