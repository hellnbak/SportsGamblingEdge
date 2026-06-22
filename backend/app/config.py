from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "local"

    database_url: str
    redis_url: str

    odds_api_key: str = ""
    odds_provider: str = "the_odds_api"
    enabled_sports: str = "nba,nhl,nfl,mlb"

    raw_storage_provider: str = "local"
    raw_data_path: str = "/app/raw_data"

    model_artifact_provider: str = "local"
    model_artifact_path: str = "/app/models"

    scraper_user_agent: str = "SportsEdgeLocalResearchBot/0.1"
    scraper_min_delay_seconds: int = 15
    scraper_timeout_seconds: int = 20
    scraper_respect_robots_txt: bool = True
    scraper_allowlist_domains: str = "example.com"

    class Config:
        env_file = ".env"


settings = Settings()
