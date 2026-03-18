# F1 Strategy Intelligence Platform

> A data-driven Formula 1 race strategy analysis system — built to simulate, optimize, predict, and compare race strategies across the 2026 season.

---

## What it does

For every race in the 2026 F1 season, this platform provides three distinct modes of intelligence:

**Before the race** — a machine learning model ingests qualifying results, historical race data, and track characteristics to output finishing position probabilities for every driver. Not "Verstappen will win" but "Russell: 33% P1, 74% top 3."

**After the race** — a counterfactual analysis engine replays the actual race through a dynamic programming optimizer, quantifies the time cost of every strategic decision, and outputs verdicts like *"Ferrari's lap 32 pit stop cost Leclerc 8.5 seconds vs the optimal lap 27 window."*

**For any race** — a strategy optimizer computes the minimum-time pit stop sequence using dynamic programming on a state graph `(lap, compound, tire_age)`, with tire degradation models trained on 36,906 laps of real F1 data.

---

## Architecture

```
f1-strategy-platform/
├── backend/
│   ├── data_pipeline/       # FastF1 ingestion, cleaning, storage
│   ├── models/              # Tire degradation models (64 track×compound pairs)
│   ├── optimizer/           # DP strategy optimizer
│   ├── comparator/          # Counterfactual analysis engine
│   ├── predictor/           # XGBoost pre-race ML predictor
│   └── api/                 # FastAPI REST + WebSocket server
├── frontend/
│   └── src/
│       ├── pages/           # Season, Race, Strategy, Compare, Leaderboard
│       ├── components/      # Navbar
│       └── utils/           # Typed API client
└── data/
    └── master_dataset.parquet   # 36,906 laps, 2024–2026
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Data | FastF1, OpenF1 API, Pandas, Parquet |
| ML | XGBoost, scikit-learn, Monte Carlo simulation |
| Optimization | Dynamic Programming, Linear Regression |
| Backend | Python, FastAPI, Uvicorn, WebSockets |
| Storage | PostgreSQL, Redis, Parquet |
| Frontend | React, TypeScript, Vite, TailwindCSS, Recharts |
| Deployment | Docker, Railway, Vercel, GitHub Actions |

---

## Core Modules

### 1. Tire Degradation Model
Trained on 36,906 real laps across 2024–2025 seasons. For each `(track, compound)` pair, fits:

```
lap_time = base_pace + (deg_rate × tire_age) + (fuel_effect × lap_number)
```

Results in 64 models. Example findings:
- Las Vegas MEDIUM: **+0.18s/lap** — highest degradation circuit
- Bahrain SOFT: **+0.13s/lap** — classic high-deg compound
- Fuel effect isolated via two-feature linear regression

### 2. DP Strategy Optimizer

Models the race as a directed graph:
- **Node:** `(lap, compound, tire_age)`
- **Edge:** continue (cost = lap time) or pit (cost = lap time + 22s penalty)
- **Objective:** shortest path = minimum total race time

Validated against real races — independently derives the Soft→Hard→Soft strategy Verstappen used at the 2024 Bahrain GP.

### 3. Pre-race ML Predictor

XGBoost model with recency-weighted training:
- 2026 races: **3× weight**
- 2025 races: **2× weight**
- 2024 races: **1× weight**

Features: qualifying position (50% signal), current season form, last 3 races rolling avg, team pace, track-specific history.

Monte Carlo simulation (1000 runs) generates probability distributions rather than fixed predictions.

### 4. Counterfactual Comparator

For any completed race + driver:
1. Extracts actual stint data from FastF1
2. Simulates actual strategy through degradation model → actual simulated time
3. Runs DP optimizer → optimal time
4. Diffs the two → quantifies seconds lost per decision

### 5. Season Leaderboard

Aggregates counterfactual analysis across all completed 2026 races:
- Team strategy efficiency rankings
- Driver strategy rankings
- Per-race best strategy awards

---

## API Endpoints

```
GET  /api/season/{year}                          → race calendar + status
GET  /api/races/{year}/{round}/predict           → ML finishing predictions
GET  /api/races/{year}/{round}/strategy          → DP optimal strategy
GET  /api/races/{year}/{round}/compare/{driver}  → counterfactual analysis
GET  /api/season/{year}/leaderboard              → season strategy rankings
WS   /ws/live/{year}/{round}                     → live race WebSocket feed
```

Full interactive docs at `http://localhost:8000/docs`

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 15+

### Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac/Linux

pip install -r requirements.txt

# Build dataset (takes ~10 min, downloads 2024-2025 seasons)
python build_dataset.py

# Train tire degradation models
python train_degradation.py

# Train race predictor
python -m predictor.train

# Start API server
uvicorn api.main:app --reload --port 8000
```

### Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`

### Environment variables

Create `backend/.env`:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=f1_strategy
DB_USER=postgres
DB_PASSWORD=yourpassword
```

---

## Data Pipeline

The platform automatically keeps itself up to date across the 2026 season:

```
After each race weekend:

Saturday (post-qualifying)
  → get_qualifying_order(2026, round)
  → predict_with_probabilities(event, qualifying)
  → predictions live on platform

Sunday (post-race)
  → python build_dataset.py     (adds new race)
  → python -m predictor.train   (retrains with recency weights)
  → model now incorporates latest 2026 results
```

---

## Key Results

| Metric | Value |
|---|---|
| Laps in dataset | 36,906 |
| Degradation models | 64 (track × compound) |
| Predictor MAE | ~2-3 positions |
| Strategy validation | Matches real F1 team decisions on 2024 Bahrain, lap-for-lap |
| Season coverage | 2024, 2025, 2026 (live) |

---

## Why this matters

This project mirrors the actual workflow of an F1 strategy engineer:

1. **Pre-race:** model the field, predict the grid
2. **Race:** compute optimal pit windows in real time
3. **Post-race:** audit every decision, quantify what was left on the table
4. **Season:** track which teams make the best strategic calls

The difference is that real F1 teams have rooms full of engineers. This platform does it with open data and a laptop.

---

## Roadmap

- [ ] Live race WebSocket page with lap-by-lap strategy updates
- [ ] What-if simulator — drag pit lap, recompute outcome instantly
- [ ] Driver pace model — add per-driver pace factor to predictions
- [ ] Deploy to Vercel + Railway for public access
- [ ] 2026 season accuracy tracker — how often does our model beat the teams?

---

## License

MIT