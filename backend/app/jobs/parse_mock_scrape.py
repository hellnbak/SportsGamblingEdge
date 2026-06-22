from pathlib import Path

from app.core.ev import american_to_implied_probability
from app.core.scrape_parser import parse_odds_from_html
from app.db.session import SessionLocal
from app.models.schema import OddsSnapshot

CONFIG = {"row_selector": ".odds-row", "sport": "nba", "sportsbook": "MockAllowedBook", "market_category": "game_market", "event_id_attr": "data-event-id", "market_attr": "data-market", "selection_selector": ".selection", "team_selector": ".team", "opponent_selector": ".opponent", "line_selector": ".line", "odds_selector": ".odds"}


def parse_mock_scrape():
    html = Path("/app/raw_data/mock_pages/mock_odds.html").read_text()
    rows = parse_odds_from_html(html, CONFIG)
    db = SessionLocal()
    try:
        for row in rows:
            db.add(OddsSnapshot(sport=row["sport"], event_id=row["event_id"], sportsbook=row["sportsbook"], market=row["market"], market_category=row["market_category"], team=row.get("team"), opponent=row.get("opponent"), selection=row["selection"], side=row.get("side"), line=row.get("line"), odds_american=row["odds_american"], implied_probability=american_to_implied_probability(row["odds_american"]), no_vig_probability=None, source="mock_scrape", raw_payload=row))
        db.commit()
        print(f"Inserted {len(rows)} mock scraped odds rows.")
    finally:
        db.close()


if __name__ == "__main__":
    parse_mock_scrape()
