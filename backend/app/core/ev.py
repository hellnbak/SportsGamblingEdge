def american_to_implied_probability(odds: int | None) -> float | None:
    if odds is None:
        return None
    if odds > 0:
        return 100 / (odds + 100)
    return abs(odds) / (abs(odds) + 100)


def no_vig_two_way(over_odds: int, under_odds: int) -> dict:
    over_raw = american_to_implied_probability(over_odds)
    under_raw = american_to_implied_probability(under_odds)
    total = over_raw + under_raw
    return {"over_no_vig": over_raw / total, "under_no_vig": under_raw / total, "vig": total - 1}


def profit_on_win(american_odds: int, stake: float = 100.0) -> float:
    if american_odds > 0:
        return stake * (american_odds / 100)
    return stake * (100 / abs(american_odds))


def expected_value(model_probability: float, american_odds: int, stake: float = 100.0) -> float:
    profit = profit_on_win(american_odds, stake)
    loss_probability = 1 - model_probability
    return (model_probability * profit) - (loss_probability * stake)


def kelly_fraction(model_probability: float, american_odds: int, fraction: float = 0.25) -> float:
    if american_odds > 0:
        b = american_odds / 100
    else:
        b = 100 / abs(american_odds)
    p = model_probability
    q = 1 - p
    full_kelly = ((b * p) - q) / b
    return max(0, full_kelly * fraction)


def confidence_score(edge: float, ev: float, line_movement_score: float = 0.5, model_stability_score: float = 0.65, sample_score: float = 0.50) -> float:
    score = 0.0
    score += min(max(edge, 0) / 0.08, 1.0) * 35
    score += min(max(ev, 0) / 15, 1.0) * 30
    score += line_movement_score * 10
    score += model_stability_score * 15
    score += sample_score * 10
    return round(score, 2)


def recommendation(ev: float, edge: float, confidence: float) -> str:
    if ev >= 8 and edge >= 0.05 and confidence >= 75:
        return "strong_positive_ev"
    if ev >= 3 and edge >= 0.025 and confidence >= 60:
        return "positive_ev"
    if ev > 0 and confidence >= 50:
        return "watchlist"
    return "no_bet"
