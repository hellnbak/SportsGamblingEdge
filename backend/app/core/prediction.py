from app.core.ev import american_to_implied_probability, confidence_score, expected_value, kelly_fraction, recommendation
from app.sports.nba.features import build_features as nba_features
from app.sports.nba.models import predict_probability as nba_predict
from app.sports.nhl.features import build_features as nhl_features
from app.sports.nhl.models import predict_probability as nhl_predict
from app.sports.nfl.features import build_features as nfl_features
from app.sports.nfl.models import predict_probability as nfl_predict
from app.sports.mlb.features import build_features as mlb_features
from app.sports.mlb.models import predict_probability as mlb_predict

SPORT_PIPELINES = {
    "nba": {"features": nba_features, "predict": nba_predict},
    "nhl": {"features": nhl_features, "predict": nhl_predict},
    "nfl": {"features": nfl_features, "predict": nfl_predict},
    "mlb": {"features": mlb_features, "predict": mlb_predict},
}


def score_market(event: dict, sport: str, line: float, odds_american: int, selection: str, no_vig_probability: float | None = None, line_movement_score: float = 0.5) -> dict:
    pipeline = SPORT_PIPELINES[sport]
    features = pipeline["features"](event)
    projected_mean, projected_std, model_probability = pipeline["predict"](features=features, line=line, selection=selection)
    implied = american_to_implied_probability(odds_american)
    edge = model_probability - (no_vig_probability if no_vig_probability is not None else implied)
    ev = expected_value(model_probability, odds_american)
    kelly = kelly_fraction(model_probability, odds_american)
    confidence = confidence_score(edge=edge, ev=ev, line_movement_score=line_movement_score)
    return {"sport": sport, "projected_mean": projected_mean, "projected_std": projected_std, "model_probability": model_probability, "implied_probability": implied, "no_vig_probability": no_vig_probability, "edge": edge, "expected_value": ev, "kelly_fraction": kelly, "confidence_score": confidence, "recommendation": recommendation(ev, edge, confidence), "features": features}
