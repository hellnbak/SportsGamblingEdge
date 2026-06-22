# Architecture

```text
React/Vite frontend
  ↓
FastAPI backend
  ↓
PostgreSQL

Redis + Celery workers
Jupyter for exploration
```

Main flow:

```text
Seed/API/Scrape/CSV source
  ↓
Raw payload storage
  ↓
Normalization
  ↓
odds_snapshots
  ↓
Prediction / EV engine
  ↓
predictions
  ↓
Dashboard / alerts / backtest
```
