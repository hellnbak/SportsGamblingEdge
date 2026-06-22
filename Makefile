.PHONY: up down rebuild seed seed-sides seed-all logs ps reset test-api mock-scrape

up:
	docker compose --env-file .env up --build

down:
	docker compose --env-file .env down

rebuild:
	docker compose --env-file .env down
	docker compose --env-file .env up --build

seed:
	docker compose --env-file .env exec api python -m app.db.init_db
	docker compose --env-file .env exec api python -m app.jobs.seed_advanced_data

seed-sides:
	docker compose --env-file .env exec api python -m app.db.init_db
	docker compose --env-file .env exec api python -m app.jobs.seed_sides_data

seed-all:
	docker compose --env-file .env exec api python -m app.db.init_db
	docker compose --env-file .env exec api python -m app.jobs.seed_advanced_data
	docker compose --env-file .env exec api python -m app.jobs.seed_sides_data

mock-scrape:
	docker compose --env-file .env exec api python -m app.jobs.parse_mock_scrape

logs:
	docker compose --env-file .env logs -f api frontend worker beat

ps:
	docker compose --env-file .env ps

reset:
	docker compose --env-file .env down -v --remove-orphans
	docker compose --env-file .env up --build

test-api:
	curl http://localhost:8000/health
	curl http://localhost:8000/api/summary | python3 -m json.tool
