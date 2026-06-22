def predict_probability(features: dict, line: float, selection: str):
    projected_mean = features.get("base_projection", line)
    projected_mean += features.get("matchup_adjustment", 0.0)
    projected_mean += features.get("role_adjustment", 0.0)
    projected_std = max(1.0, abs(projected_mean) * 0.18)
    edge_units = (projected_mean - line) / projected_std
    probability = 0.50 + max(-0.20, min(0.20, edge_units * 0.10))
    if selection.lower() == "under":
        probability = 1 - probability
    return projected_mean, projected_std, max(0.05, min(0.95, probability))
