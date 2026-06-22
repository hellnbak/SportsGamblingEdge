from fastapi import Depends, FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.jobs.scrape_allowed_odds import scrape_allowed_odds
from app.models.schema import OddsSnapshot, Prediction, Result

app = FastAPI(title="Sports Edge Local API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


def prediction_to_dict(row: Prediction) -> dict:
    return {
        "id": row.id,
        "sport": row.sport,
        "event_id": row.event_id,
        "player_name": row.player_name,
        "team": row.team,
        "opponent": row.opponent,
        "market": row.market,
        "market_category": "player_prop" if row.player_name else "game_market",
        "sportsbook": row.sportsbook,
        "selection": row.selection,
        "line": row.line,
        "odds_american": row.odds_american,
        "projected_mean": row.projected_mean,
        "projected_std": row.projected_std,
        "model_probability": row.model_probability,
        "implied_probability": row.implied_probability,
        "no_vig_probability": row.no_vig_probability,
        "edge": row.edge,
        "expected_value": row.expected_value,
        "kelly_fraction": row.kelly_fraction,
        "confidence_score": row.confidence_score,
        "recommendation": row.recommendation,
        "explanation": row.explanation,
        "created_at": row.created_at,
    }


@app.get("/api/opportunities")
def opportunities(sport: str | None = None, market_category: str | None = None, market: str | None = None, min_ev: float = -999, min_confidence: float = 0, recommendation: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Prediction)
    if sport:
        query = query.filter(Prediction.sport == sport)
    if market:
        query = query.filter(Prediction.market == market)
    if market_category == "player_prop":
        query = query.filter(Prediction.player_name.isnot(None))
    if market_category == "game_market":
        query = query.filter(Prediction.player_name.is_(None))
    if recommendation:
        query = query.filter(Prediction.recommendation == recommendation)
    rows = query.filter(Prediction.expected_value >= min_ev).filter(Prediction.confidence_score >= min_confidence).order_by(Prediction.expected_value.desc()).limit(500).all()
    return [prediction_to_dict(row) for row in rows]


@app.get("/api/game-markets")
def game_markets(sport: str | None = None, market: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Prediction).filter(Prediction.player_name.is_(None))
    if sport:
        query = query.filter(Prediction.sport == sport)
    if market:
        query = query.filter(Prediction.market == market)
    return [prediction_to_dict(row) for row in query.order_by(Prediction.expected_value.desc()).limit(500).all()]


@app.get("/api/player-props")
def player_props(sport: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Prediction).filter(Prediction.player_name.isnot(None))
    if sport:
        query = query.filter(Prediction.sport == sport)
    return [prediction_to_dict(row) for row in query.order_by(Prediction.expected_value.desc()).limit(500).all()]


@app.get("/api/best-game-markets")
def best_game_markets(sport: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Prediction).filter(Prediction.player_name.is_(None))
    if sport:
        query = query.filter(Prediction.sport == sport)
    grouped = {}
    for row in query.order_by(Prediction.expected_value.desc()).limit(500).all():
        key = (row.sport, row.event_id, row.market, row.selection, row.line)
        if key not in grouped or (row.expected_value or -999) > (grouped[key].expected_value or -999):
            grouped[key] = row
    best_rows = sorted(grouped.values(), key=lambda r: r.expected_value or -999, reverse=True)
    return [prediction_to_dict(row) for row in best_rows[:200]]


@app.get("/api/alerts")
def alerts(sport: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Prediction).filter(Prediction.expected_value >= 5, Prediction.confidence_score >= 60, Prediction.recommendation.in_(["positive_ev", "strong_positive_ev"]))
    if sport:
        query = query.filter(Prediction.sport == sport)
    return [prediction_to_dict(row) for row in query.order_by(Prediction.confidence_score.desc()).limit(100).all()]


@app.get("/api/line-movement")
def line_movement(sport: str | None = None, event_id: str | None = None, db: Session = Depends(get_db)):
    query = db.query(OddsSnapshot)
    if sport:
        query = query.filter(OddsSnapshot.sport == sport)
    if event_id:
        query = query.filter(OddsSnapshot.event_id == event_id)
    rows = query.order_by(OddsSnapshot.event_id.asc(), OddsSnapshot.sportsbook.asc(), OddsSnapshot.market.asc(), OddsSnapshot.captured_at.asc()).limit(1000).all()
    return [odds_to_dict(row) for row in rows]


def odds_to_dict(row: OddsSnapshot) -> dict:
    return {"id": row.id, "sport": row.sport, "event_id": row.event_id, "sportsbook": row.sportsbook, "market": row.market, "market_category": row.market_category, "player_name": row.player_name, "team": row.team, "opponent": row.opponent, "selection": row.selection, "side": row.side, "line": row.line, "odds_american": row.odds_american, "implied_probability": row.implied_probability, "no_vig_probability": row.no_vig_probability, "source": row.source, "captured_at": row.captured_at}


@app.get("/api/odds")
def odds(sport: str | None = None, market_category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(OddsSnapshot)
    if sport:
        query = query.filter(OddsSnapshot.sport == sport)
    if market_category:
        query = query.filter(OddsSnapshot.market_category == market_category)
    return [odds_to_dict(row) for row in query.order_by(OddsSnapshot.captured_at.desc()).limit(500).all()]


@app.get("/api/backtest/summary")
def backtest_summary(sport: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Result)
    if sport:
        query = query.filter(Result.sport == sport)
    rows = query.all()
    total = len(rows)
    wins = sum(1 for r in rows if r.won)
    pushes = sum(1 for r in rows if r.push)
    losses = total - wins - pushes
    profit = sum((r.profit_loss or 0) for r in rows)
    risked = total * 100
    by_sport = []
    for s in sorted(set(r.sport for r in rows)):
        sport_rows = [r for r in rows if r.sport == s]
        sport_total = len(sport_rows)
        sport_wins = sum(1 for r in sport_rows if r.won)
        sport_profit = sum((r.profit_loss or 0) for r in sport_rows)
        by_sport.append({"sport": s, "bets": sport_total, "wins": sport_wins, "losses": sport_total - sport_wins, "win_rate": sport_wins / sport_total if sport_total else 0, "profit_loss": sport_profit, "roi": sport_profit / (sport_total * 100) if sport_total else 0})
    return {"bets": total, "wins": wins, "losses": losses, "pushes": pushes, "win_rate": wins / total if total else 0, "profit_loss": profit, "roi": profit / risked if risked else 0, "by_sport": by_sport}


@app.get("/api/summary")
def summary(db: Session = Depends(get_db)):
    by_sport = db.query(Prediction.sport, func.count(Prediction.id).label("count"), func.avg(Prediction.expected_value).label("avg_ev"), func.max(Prediction.expected_value).label("max_ev")).group_by(Prediction.sport).all()
    return {"predictions": db.query(Prediction).count(), "game_markets": db.query(Prediction).filter(Prediction.player_name.is_(None)).count(), "player_props": db.query(Prediction).filter(Prediction.player_name.isnot(None)).count(), "odds_snapshots": db.query(OddsSnapshot).count(), "results": db.query(Result).count(), "by_sport": [{"sport": row.sport, "count": row.count, "avg_ev": float(row.avg_ev or 0), "max_ev": float(row.max_ev or 0)} for row in by_sport]}


@app.post("/api/scrape/allowed-odds")
async def scrape_allowed_odds_endpoint(config_path: str = Query(default="app/scraper_configs/example_allowed_site.json")):
    return await scrape_allowed_odds(config_path)
