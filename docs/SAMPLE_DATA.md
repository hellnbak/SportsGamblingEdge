# Sample Data

The sample data is synthetic and not betting advice.

Seed jobs:

```bash
docker compose --env-file .env exec api python -m app.jobs.seed_advanced_data
docker compose --env-file .env exec api python -m app.jobs.seed_sides_data
docker compose --env-file .env exec api python -m app.jobs.parse_mock_scrape
```
