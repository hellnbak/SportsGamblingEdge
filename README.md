# Sports Edge Local

Sports Edge Local is a local-first sports betting analytics research platform for NBA, NHL, NFL, and MLB markets.

It supports:

- Game markets / sides: moneyline, spread, total, puck line, run line
- Player-prop scaffolding
- Expected value calculations
- Implied probability and no-vig probability
- Fractional Kelly sizing
- Line movement snapshots
- Backtesting scaffolding
- Alert candidates
- Local dashboard
- PostgreSQL storage
- Redis/Celery workers
- Optional allowed-source scraping framework

> This project is for research, analytics, and education. It does not place bets, automate betting, bypass access controls, or guarantee outcomes.

## Quick start

```bash
cp .env.example .env
docker compose --env-file .env up --build
```

In another terminal:

```bash
docker compose --env-file .env exec api python -m app.db.init_db
docker compose --env-file .env exec api python -m app.jobs.seed_advanced_data
docker compose --env-file .env exec api python -m app.jobs.seed_sides_data
docker compose --env-file .env exec api python -m app.jobs.parse_mock_scrape
```

Open:

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- Jupyter: http://localhost:8888?token=sportsedge

## Useful commands

```bash
docker compose --env-file .env ps
docker compose --env-file .env logs -f api frontend worker beat
curl http://localhost:8000/health
curl http://localhost:8000/api/summary | python3 -m json.tool
```

## Scraping policy

The included scraper framework is intentionally restrictive. It supports only domain-allowlisted, robots-aware, low-rate, public/authorized HTML fetching. It does not include anti-bot bypass, geofence bypass, CAPTCHA solving, hidden/private API extraction, login scraping, proxy evasion, or automated betting.

See `SCRAPING_POLICY.md`.

## Disclaimer

This software is not financial advice and does not guarantee outcomes. Betting involves risk. See `DISCLAIMER.md`.
