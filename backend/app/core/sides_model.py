from app.core.ev import american_to_implied_probability, confidence_score, expected_value, kelly_fraction, recommendation


def no_vig_for_two_prices(price_a: int, price_b: int) -> tuple[float, float, float]:
    prob_a = american_to_implied_probability(price_a)
    prob_b = american_to_implied_probability(price_b)
    total = prob_a + prob_b
    return prob_a / total, prob_b / total, total - 1


def estimate_moneyline_probability(sport: str, team_rating_edge: float, home_flag: bool) -> float:
    base = 0.50
    sport_multiplier = {"nba": 0.035, "nhl": 0.025, "nfl": 0.040, "mlb": 0.028}.get(sport, 0.03)
    home_bonus = 0.025 if home_flag else -0.005
    return max(0.05, min(0.95, base + (team_rating_edge * sport_multiplier) + home_bonus))


def estimate_spread_cover_probability(sport: str, projected_margin: float, spread_line: float, selected_is_home: bool) -> float:
    cover_edge_points = projected_margin + spread_line
    sport_scale = {"nba": 0.035, "nhl": 0.060, "nfl": 0.045, "mlb": 0.080}.get(sport, 0.04)
    return max(0.05, min(0.95, 0.50 + (cover_edge_points * sport_scale)))


def estimate_total_probability(sport: str, projected_total: float, total_line: float, selection: str) -> float:
    total_edge = projected_total - total_line
    sport_scale = {"nba": 0.020, "nhl": 0.090, "nfl": 0.030, "mlb": 0.070}.get(sport, 0.03)
    probability = 0.50 + (total_edge * sport_scale) if selection.lower() == "over" else 0.50 - (total_edge * sport_scale)
    return max(0.05, min(0.95, probability))


def score_side_market(sport: str, market: str, selection: str, odds_american: int, no_vig_probability: float, projected_margin: float | None = None, projected_total: float | None = None, spread_line: float | None = None, total_line: float | None = None, team_rating_edge: float | None = None, home_flag: bool = False) -> dict:
    if market == "moneyline":
        model_probability = estimate_moneyline_probability(sport, team_rating_edge or 0, home_flag)
        projected_mean = projected_margin
    elif market in ["spread", "puck_line", "run_line"]:
        model_probability = estimate_spread_cover_probability(sport, projected_margin or 0, spread_line or 0, home_flag)
        projected_mean = projected_margin
    elif market == "total":
        model_probability = estimate_total_probability(sport, projected_total or 0, total_line or 0, selection)
        projected_mean = projected_total
    else:
        model_probability = 0.50
        projected_mean = None
    implied = american_to_implied_probability(odds_american)
    edge = model_probability - no_vig_probability
    ev = expected_value(model_probability, odds_american)
    kelly = kelly_fraction(model_probability, odds_american)
    confidence = confidence_score(edge=edge, ev=ev, line_movement_score=0.55)
    return {"model_probability": model_probability, "implied_probability": implied, "no_vig_probability": no_vig_probability, "edge": edge, "expected_value": ev, "kelly_fraction": kelly, "confidence_score": confidence, "recommendation": recommendation(ev, edge, confidence), "projected_mean": projected_mean}
