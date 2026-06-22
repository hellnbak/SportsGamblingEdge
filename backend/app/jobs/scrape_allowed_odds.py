import asyncio
import json
from pathlib import Path

from app.core.ev import american_to_implied_probability
from app.core.polite_scraper import polite_fetch
from app.core.scrape_parser import parse_odds_from_html
from app.db.session import SessionLocal
from app.models.schema import OddsSnapshot


def load_config(config_path: str) -> dict:
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Scraper config not found: {config_path}")
    return json.loads(path.read_text())


async def scrape_allowed_odds(config_path: str):
    config = load_config(config_path)
    result = await polite_fetch(config["url"])
    rows = parse_odds_from_html(result.text, config["selector_config"])
    db = SessionLocal()
    try:
        for row in rows:
            db.add(OddsSnapshot(sport=row["sport"], event_id=row["event_id"], sportsbook=row["sportsbook"], market=row["market"], market_category=row["market_category"], player_name=None, team=row.get("team"), opponent=row.get("opponent"), selection=row["selection"], side=row.get("side"), line=row.get("line"), odds_american=row["odds_american"], implied_probability=american_to_implied_probability(row["odds_american"]), no_vig_probability=None, source=row["source"], raw_payload={"config_name": config.get("name"), "url": config["url"], "raw_file": result.raw_file, "parsed_row": row}))
        db.commit()
        output = {"config": config.get("name"), "url": config["url"], "raw_file": result.raw_file, "parsed_rows": len(rows), "inserted": len(rows)}
        print(json.dumps(output, indent=2))
        return output
    finally:
        db.close()


async def main():
    await scrape_allowed_odds("app/scraper_configs/example_allowed_site.json")


if __name__ == "__main__":
    asyncio.run(main())
