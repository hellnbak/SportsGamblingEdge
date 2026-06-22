from datetime import datetime, timezone, timedelta

from app.core.ev import american_to_implied_probability
from app.core.sides_model import no_vig_for_two_prices, score_side_market
from app.db.session import SessionLocal
from app.models.schema import OddsSnapshot, Prediction, Result, Sport

BOOKS = ["DraftKings", "FanDuel", "BetMGM", "Caesars", "ESPNBet"]
GAMES = [
    {"sport": "nba", "league": "NBA", "event_id": "sides_nba_lal_den", "game": "LAL @ DEN", "away_team": "LAL", "home_team": "DEN", "projected_margin_home": 5.8, "projected_total": 226.5, "home_rating_edge": 1.4, "markets": {"moneyline": {"home": -190, "away": 160}, "spread": {"home_line": -4.5, "home_odds": -110, "away_line": 4.5, "away_odds": -110}, "total": {"line": 224.5, "over_odds": -110, "under_odds": -110}}},
    {"sport": "nhl", "league": "NHL", "event_id": "sides_nhl_tor_bos", "game": "TOR @ BOS", "away_team": "TOR", "home_team": "BOS", "projected_margin_home": 0.35, "projected_total": 5.7, "home_rating_edge": 0.5, "markets": {"moneyline": {"home": -130, "away": 110}, "puck_line": {"home_line": -1.5, "home_odds": 190, "away_line": 1.5, "away_odds": -230}, "total": {"line": 6.0, "over_odds": 100, "under_odds": -120}}},
    {"sport": "nfl", "league": "NFL", "event_id": "sides_nfl_kc_buf", "game": "KC @ BUF", "away_team": "KC", "home_team": "BUF", "projected_margin_home": 1.2, "projected_total": 49.5, "home_rating_edge": 0.2, "markets": {"moneyline": {"home": -120, "away": 100}, "spread": {"home_line": -1.5, "home_odds": -110, "away_line": 1.5, "away_odds": -110}, "total": {"line": 47.5, "over_odds": -110, "under_odds": -110}}},
    {"sport": "mlb", "league": "MLB", "event_id": "sides_mlb_lad_sfg", "game": "LAD @ SFG", "away_team": "LAD", "home_team": "SFG", "projected_margin_home": -0.65, "projected_total": 7.4, "home_rating_edge": -0.9, "markets": {"moneyline": {"home": 135, "away": -155}, "run_line": {"home_line": 1.5, "home_odds": -150, "away_line": -1.5, "away_odds": 130}, "total": {"line": 8.0, "over_odds": -105, "under_odds": -115}}},
]


def insert(db, **kw):
    snapshot = OddsSnapshot(**{k: kw[k] for k in ["sport", "event_id", "game_start_time", "sportsbook", "market", "market_category", "team", "opponent", "selection", "side", "line", "odds_american", "implied_probability", "no_vig_probability", "source", "raw_payload"]})
    db.add(snapshot)
    scored = score_side_market(sport=kw["sport"], market=kw["market"], selection=kw["selection"], odds_american=kw["odds_american"], no_vig_probability=kw["no_vig_probability"], projected_margin=kw["projected_margin"], projected_total=kw["projected_total"], spread_line=kw["line"] if kw["market"] in ["spread", "puck_line", "run_line"] else None, total_line=kw["line"] if kw["market"] == "total" else None, team_rating_edge=kw["team_rating_edge"], home_flag=kw["home_flag"])
    pred = Prediction(sport=kw["sport"], event_id=kw["event_id"], game_start_time=kw["game_start_time"], team=kw["team"], opponent=kw["opponent"], market=kw["market"], sportsbook=kw["sportsbook"], selection=kw["selection"], line=kw["line"], odds_american=kw["odds_american"], projected_mean=scored["projected_mean"], model_probability=scored["model_probability"], implied_probability=scored["implied_probability"], no_vig_probability=scored["no_vig_probability"], edge=scored["edge"], expected_value=scored["expected_value"], kelly_fraction=scored["kelly_fraction"], confidence_score=scored["confidence_score"], recommendation=scored["recommendation"], explanation={"summary": "Seeded sides/team market signal."})
    db.add(pred)
    db.flush()
    return pred


def seed_sides_data():
    db = SessionLocal()
    try:
        for sport_key, league, display in [("nba", "NBA", "NBA"), ("nhl", "NHL", "NHL"), ("nfl", "NFL", "NFL"), ("mlb", "MLB", "MLB")]:
            if not db.query(Sport).filter(Sport.sport_key == sport_key).first():
                db.add(Sport(sport_key=sport_key, league=league, display_name=display))
        db.commit()
        now = datetime.now(timezone.utc)
        created = []
        for idx, game in enumerate(GAMES):
            sport, home, away = game["sport"], game["home_team"], game["away_team"]
            game_start = now + timedelta(hours=4 + idx * 3)
            line_market = "puck_line" if sport == "nhl" else "run_line" if sport == "mlb" else "spread"
            for bi, book in enumerate(BOOKS):
                line_shift, odds_shift = [0, 0.5, -0.5, 0, 0.5][bi], [0, -5, 5, -10, 10][bi]
                # moneyline
                ml = game["markets"]["moneyline"]
                home_nv, away_nv, _ = no_vig_for_two_prices(ml["home"], ml["away"])
                for team, opp, odds, nv, pm, rating, home_flag in [(home, away, ml["home"]+odds_shift, home_nv, game["projected_margin_home"], game["home_rating_edge"], True), (away, home, ml["away"]-odds_shift, away_nv, -game["projected_margin_home"], -game["home_rating_edge"], False)]:
                    created.append(insert(db, sport=sport, event_id=game["event_id"], game_start_time=game_start, sportsbook=book, market="moneyline", market_category="game_market", team=team, opponent=opp, selection=team, side="moneyline", line=None, odds_american=odds, implied_probability=american_to_implied_probability(odds), no_vig_probability=nv, source="sides_seed", raw_payload={**game, "book": book}, projected_margin=pm, projected_total=game["projected_total"], team_rating_edge=rating, home_flag=home_flag))
                # spread-like
                lm = game["markets"][line_market]
                home_nv, away_nv, _ = no_vig_for_two_prices(lm["home_odds"], lm["away_odds"])
                created.append(insert(db, sport=sport, event_id=game["event_id"], game_start_time=game_start, sportsbook=book, market=line_market, market_category="game_market", team=home, opponent=away, selection=home, side=line_market, line=lm["home_line"]+line_shift, odds_american=lm["home_odds"]+odds_shift, implied_probability=american_to_implied_probability(lm["home_odds"]+odds_shift), no_vig_probability=home_nv, source="sides_seed", raw_payload={**game, "book": book}, projected_margin=game["projected_margin_home"], projected_total=game["projected_total"], team_rating_edge=game["home_rating_edge"], home_flag=True))
                created.append(insert(db, sport=sport, event_id=game["event_id"], game_start_time=game_start, sportsbook=book, market=line_market, market_category="game_market", team=away, opponent=home, selection=away, side=line_market, line=lm["away_line"]-line_shift, odds_american=lm["away_odds"]-odds_shift, implied_probability=american_to_implied_probability(lm["away_odds"]-odds_shift), no_vig_probability=away_nv, source="sides_seed", raw_payload={**game, "book": book}, projected_margin=-game["projected_margin_home"], projected_total=game["projected_total"], team_rating_edge=-game["home_rating_edge"], home_flag=False))
                # totals
                tm = game["markets"]["total"]
                over_nv, under_nv, _ = no_vig_for_two_prices(tm["over_odds"], tm["under_odds"])
                total_line = tm["line"] + (0.5 if bi in [1, 4] else 0)
                for selection, side, odds, nv in [("Over", "over", tm["over_odds"]+odds_shift, over_nv), ("Under", "under", tm["under_odds"]-odds_shift, under_nv)]:
                    created.append(insert(db, sport=sport, event_id=game["event_id"], game_start_time=game_start, sportsbook=book, market="total", market_category="game_market", team=None, opponent=None, selection=selection, side=side, line=total_line, odds_american=odds, implied_probability=american_to_implied_probability(odds), no_vig_probability=nv, source="sides_seed", raw_payload={**game, "book": book}, projected_margin=game["projected_margin_home"], projected_total=game["projected_total"], team_rating_edge=game["home_rating_edge"], home_flag=False))
        db.commit()
        for idx, pred in enumerate(created[:20]):
            won = idx % 3 != 0
            db.add(Result(prediction_id=pred.id, sport=pred.sport, event_id=pred.event_id, player_name=pred.player_name, market=pred.market, result_value=1 if won else 0, line=pred.line, odds_american=pred.odds_american, won=won, push=False, profit_loss=(90.91 if won else -100), closing_line=pred.line, closing_odds=(pred.odds_american or -110) - 5, closing_line_value=0.5, settled_at=now))
        db.commit()
        print(f"Seeded sides/team market data successfully. Created predictions: {len(created)}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_sides_data()
