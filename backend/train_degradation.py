from data_pipeline.store import load_from_parquet
from models.tire_degradation import train_degradation_model, save_models

# Load master dataset
print("Loading dataset...")
df = load_from_parquet("master_dataset.parquet")
print(f"Loaded {len(df)} laps")

# Train
print("\nTraining degradation models...")
models, results = train_degradation_model(df)

# Show results
print(f"\nTrained {len(models)} models (track + compound combinations)\n")
print("Top 10 highest degradation rates:")
print(results.head(10)[['EventName', 'Compound', 'base_pace', 'deg_rate', 'r2_score', 'sample_size']].to_string(index=False))

print("\nTop 10 lowest degradation rates:")
print(results.tail(10)[['EventName', 'Compound', 'base_pace', 'deg_rate', 'r2_score', 'sample_size']].to_string(index=False))

# Save
save_models(models)
print("\nDone!")