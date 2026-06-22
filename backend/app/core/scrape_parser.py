from bs4 import BeautifulSoup


def parse_american_odds(value: str | None) -> int | None:
    if value is None:
        return None
    cleaned = value.strip().replace("−", "-").replace("+", "")
    if cleaned in ["", "-"]:
        return None
    try:
        return int(cleaned)
    except ValueError:
        return None


def parse_line(value: str | None) -> float | None:
    if value is None:
        return None
    cleaned = value.strip().replace("−", "-").replace("+", "")
    if cleaned in ["", "-"]:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_odds_from_html(html: str, selector_config: dict) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    rows = []
    for row in soup.select(selector_config["row_selector"]):
        def text_for(selector):
            if not selector:
                return None
            el = row.select_one(selector)
            return el.get_text(strip=True) if el else None
        event_id = row.get(selector_config.get("event_id_attr", "data-event-id"))
        market = row.get(selector_config.get("market_attr", "data-market"))
        selection = text_for(selector_config.get("selection_selector"))
        team = text_for(selector_config.get("team_selector"))
        opponent = text_for(selector_config.get("opponent_selector"))
        line = parse_line(text_for(selector_config.get("line_selector")))
        odds = parse_american_odds(text_for(selector_config.get("odds_selector")))
        if not event_id or not market or not selection or odds is None:
            continue
        side = selection.lower()
        if market in ["spread", "puck_line", "run_line"]:
            side = "spread"
        elif market == "moneyline":
            side = "moneyline"
        elif market == "total":
            side = selection.lower()
        rows.append({"sport": selector_config["sport"], "event_id": event_id, "sportsbook": selector_config.get("sportsbook", "AllowedScrapeSource"), "market": market, "market_category": selector_config.get("market_category", "game_market"), "selection": selection, "team": team, "opponent": opponent, "side": side, "line": line, "odds_american": odds, "source": "allowed_scraper"})
    return rows
