import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

from app.config import settings


class ScraperPolicyError(Exception):
    pass


@dataclass
class ScrapeResult:
    url: str
    status_code: int
    content_type: str | None
    text: str
    raw_file: str


_LAST_FETCH_BY_DOMAIN: dict[str, float] = {}


def domain_from_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in ["http", "https"]:
        raise ScraperPolicyError("Only http and https URLs are allowed.")
    if not parsed.netloc:
        raise ScraperPolicyError("URL is missing a domain.")
    return parsed.netloc.lower()


def allowed_domains() -> set[str]:
    return {d.strip().lower() for d in settings.scraper_allowlist_domains.split(",") if d.strip()}


def is_domain_allowed(domain: str) -> bool:
    for allowed_domain in allowed_domains():
        if domain == allowed_domain or domain.endswith("." + allowed_domain):
            return True
    return False


def check_rate_limit(domain: str):
    min_delay = max(1, int(settings.scraper_min_delay_seconds))
    now = time.time()
    last = _LAST_FETCH_BY_DOMAIN.get(domain)
    if last is not None:
        elapsed = now - last
        if elapsed < min_delay:
            time.sleep(min_delay - elapsed)
    _LAST_FETCH_BY_DOMAIN[domain] = time.time()


async def robots_allowed(url: str, domain: str) -> bool:
    if not settings.scraper_respect_robots_txt:
        return True
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{domain}/robots.txt"
    parser = RobotFileParser()
    parser.set_url(robots_url)
    try:
        async with httpx.AsyncClient(timeout=settings.scraper_timeout_seconds, headers={"User-Agent": settings.scraper_user_agent}, follow_redirects=True) as client:
            response = await client.get(robots_url)
        if response.status_code >= 400:
            return False
        parser.parse(response.text.splitlines())
        return parser.can_fetch(settings.scraper_user_agent, url)
    except Exception:
        return False


def save_raw_html(url: str, html: str) -> str:
    domain = domain_from_url(url).replace(":", "_")
    ts = int(time.time())
    out_dir = Path(settings.raw_data_path) / "scrapes" / domain
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{ts}.html"
    out_file.write_text(html, encoding="utf-8")
    return str(out_file)


async def polite_fetch(url: str) -> ScrapeResult:
    domain = domain_from_url(url)
    if not is_domain_allowed(domain):
        raise ScraperPolicyError(f"Domain '{domain}' is not allowlisted. Add it to SCRAPER_ALLOWLIST_DOMAINS only if authorized.")
    if not await robots_allowed(url, domain):
        raise ScraperPolicyError(f"robots.txt does not allow this fetch for user agent '{settings.scraper_user_agent}', or robots.txt could not be read.")
    check_rate_limit(domain)
    async with httpx.AsyncClient(timeout=settings.scraper_timeout_seconds, headers={"User-Agent": settings.scraper_user_agent, "Accept": "text/html,application/xhtml+xml"}, follow_redirects=True) as client:
        response = await client.get(url)
    if response.status_code == 429:
        raise ScraperPolicyError("Received 429 rate-limit response. Back off and reduce frequency.")
    if response.status_code in [401, 403]:
        raise ScraperPolicyError(f"Received HTTP {response.status_code}. Access denied. No bypass attempted.")
    if response.status_code >= 400:
        raise ScraperPolicyError(f"Received HTTP {response.status_code}.")
    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type and "application/xhtml" not in content_type:
        raise ScraperPolicyError(f"Unsupported content type: {content_type}")
    raw_file = save_raw_html(url, response.text)
    return ScrapeResult(url=url, status_code=response.status_code, content_type=content_type, text=response.text, raw_file=raw_file)
