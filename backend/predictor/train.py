import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

from data_pipeline.store import load_from_parquet
from predictor.features import build_feature_matrix, FEATURE_COLS, TARGET_COL, CURRENT_YEAR

MODEL_PATH = Path(__file__).parent / "race_predictor.pkl"
META_PATH  = Path(__file__).parent / "predictor_meta.pkl"


def train_predictor():
    print("Loading dataset...")
    df = load_from_parquet("master_dataset.parquet")

    print("Building features...")
    features_df = build_feature_matrix(df)

    print(f"Training on {len(features_df)} race entries...")

    X = features_df[FEATURE_COLS]
    y = features_df[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = XGBRegressor(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        verbosity=0
    )

    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    print(f"MAE: {mae:.2f} positions")

    # Feature importance
    importance = pd.Series(
        model.feature_importances_,
        index=FEATURE_COLS
    ).sort_values(ascending=False)
    print("\nFeature importance:")
    print(importance.round(4))

    # Save model + metadata
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)

    # Save encoding maps for inference
    # Inside train_predictor(), replace the meta dict with this:
    meta = {
        'driver_map': dict(enumerate(pd.Categorical(
            features_df['Driver']).categories)),
        'team_map': dict(enumerate(pd.Categorical(
            features_df['Team']).categories)),
        'track_map': dict(enumerate(pd.Categorical(
            features_df['EventName']).categories)),

        # Career averages (low weight)
        'driver_avg_finish':  features_df.groupby(
            'Driver')['finishing_position'].mean().to_dict(),
        'team_avg_finish':    features_df.groupby(
            'Team')['finishing_position'].mean().to_dict(),
        'track_driver_avg':   features_df.groupby(
            ['EventName', 'Driver'])['finishing_position'].mean().to_dict(),

        # Current season averages (high weight)
        'current_season_avg': features_df[
            features_df['Year'] == CURRENT_YEAR
        ].groupby('Driver')['finishing_position'].mean().to_dict(),

        'recent_3race_avg':   features_df.groupby(
            'Driver')['recent_3race_avg'].last().to_dict(),

        'team_current_avg':   features_df[
            features_df['Year'] == CURRENT_YEAR
        ].groupby('Team')['finishing_position'].mean().to_dict(),

        # Globals
        'avg_lap_time_global': features_df['avg_lap_time'].mean(),
        'std_lap_time_global': features_df['avg_lap_time'].std(),
        'num_stints_global':   features_df['num_stints'].mean(),
    }

    with open(META_PATH, 'wb') as f:
        pickle.dump(meta, f)

    print(f"\nModel saved to {MODEL_PATH}")
    return model, mae


if __name__ == "__main__":
    train_predictor()