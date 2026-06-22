def build_features(event: dict) -> dict:
    return {
        "base_projection": event.get("base_projection", 1.0),
        "pace_or_environment": event.get("pace_or_environment", 1.0),
        "matchup_adjustment": event.get("matchup_adjustment", 0.0),
        "role_adjustment": event.get("role_adjustment", 0.0),
    }
