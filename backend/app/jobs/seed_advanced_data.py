from datetime import datetime, timezone, timedelta

from app.core.ev import american_to_implied_probability, no_vig_two_way
from app.core.prediction import score_market
from app.db.session import SessionLocal
from app.models.schema import OddsSnapshot, Prediction, Result, Sport

BOOKS = ["DraftKings", "FanDuel", "BetMGM", "Caesars", "ESPNBet"]
ADVANCED_MARKETS = [
    {"sport": "nba", "league": "NBA", "event_id": "nba_lal_den_1", "game": "LAL @ DEN", "player_name": "Demo NBA Scorer", "market": "player_points", "selection": "over", "line": 24.5, "over_odds": -110, "under_odds": -110, "base_projection": 26.0, "line_open": 23.5},
    {"sport": "nba", "league": "NBA", "event_id": "nba_bos_mia_1", "game": "BOS @ MIA", "player_name": "Demo NBA Facilitator", "market": "player_assists", "selection": "over", "line": 6.5, "over_odds": 105, "under_odds": -125, "base_projection": 7.3, "line_open": 6.0},
    {"sport": "nhl", "league": "NHL", "event_id": "nhl_tor_bos_1", "game": "TOR @ BOS", "player_name": "Demo NHL Shooter", "market": "player_shots_on_goal", "selection": "over", "line": 3.5, "over_odds": -105, "under_odds": -115, "base_projection": 3.8, "line_open": 3.0},
    {"sport": "nfl", "league": "NFL", "event_id": "nfl_kc_buf_1", "game": "KC @ BUF", "player_name": "Demo NFL Receiver", "market": "player_receiving_yards", "selection": "over", "line": 58.5, "over_odds": -110, "under_odds": -110, "base_projection": 64.0, "line_open": 55.5},
    {"sport": "mlb", "league": "MLB", "event_id": "mlb_lad_sfg_1", "game": "LAD @ SFG", "player_name": "Demo MLB Pitcher", "market": "pitcher_strikeouts", "selection": "over", "line": 5.5, "over_odds": -115, "under_odds": -105, "base_projection": 6.4, "line_open": 5.0},
]


def seed_advanced_data():
    db = SessionLocal()
    try:
        for sport_key, league, display in [("nba", "NBA", "NBA"), ("nhl", "NHL", "NHL"), ("nfl", "NFL", "NFL"), ("mlb", "MLB", "MLB")]:
            if not db.query(Sport).filter(Sport.sport_key == sport_key).first():
                db.add(Sport(sport_key=sport_key, league=league, display_name=display))
        db.commit()
        now = datetime.now(timezone.utc)
        for item in ADVANCED_MARKETS:
            game_start = now + timedelta(hours=12)
            novig = no_vig_two_way(item["over_odds"], item["under_odds"])
            for book_index, book in enumerate(BOOKS):
                line = item["line"] + [0, 0.5, -0.5, 0, 0.5][book_index]
                odds = item["over_odds"] + [-5, 0, 5, -10, 10][book_index]
                nv_prob = novig["over_no_vig"]
                for snap_idx, hours_ago in enumerate([6, 2, 0]):
                    snap_line = item["line_open"] if snap_idx == 0 else ((item["line_open"] + line) / 2 if snap_idx == 1 else line)
                    db.add(OddsSnapshot(sport=item["sport"], event_id=item["event_id"], game_start_time=game_start, sportsbook=book, market=item["market"], market_category="player_prop", player_name=item["player_name"], selection=item["selection"], side=item["selection"], line=snap_line, odds_american=odds, implied_probability=american_to_implied_probability(odds), no_vig_probability=nv_prob, source="advanced_seed", raw_payload={**item, "book": book}, captured_at=now - timedelta(hours=hours_ago)))
                scored = score_market(event=item, sport=item["sport"], line=line, odds_american=odds, selection=item["selection"], no_vig_probability=nv_prob, line_movement_score=min(1.0, abs(line - item["line_open"]) / 2.5))
                pred = Prediction(sport=item["sport"], event_id=item["event_id"], game_start_time=game_start, player_name=item["player_name"], market=item["market"], sportsbook=book, selection=item["selection"], line=line, odds_american=odds, projected_mean=scored["projected_mean"], projected_std=scored["projected_std"], model_probability=scored["model_probability"], implied_probability=scored["implied_probability"], no_vig_probability=scored["no_vig_probability"], edge=scored["edge"], expected_value=scored["expected_value"], kelly_fraction=scored["kelly_fraction"], confidence_score=scored["confidence_score"], recommendation=scored["recommendation"], explanation={"summary": "Advanced seeded player-prop signal.", "game": item["game"], "features": scored["features"]})
                db.add(pred)
        db.commit()
        for idx, pred in enumerate(db.query(Prediction).filter(Prediction.player_name.isnot(None)).limit(10).all()):
            won = idx % 2 == 0
            db.add(Result(prediction_id=pred.id, sport=pred.sport, event_id=pred.event_id, player_name=pred.player_name, market=pred.market, result_value=(pred.line or 0) + (1 if won else -1), line=pred.line, odds_american=pred.odds_american, won=won, push=False, profit_loss=(90.91 if won else -100), closing_line=(pred.line or 0) + 0.5, closing_odds=(pred.odds_american or -110) - 5, closing_line_value=0.5, settled_at=now))
        db.commit()
        print("Seeded advanced multi-sport data successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_advanced_data()
