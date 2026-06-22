from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def utcnow():
    return datetime.now(timezone.utc)


class Sport(Base):
    __tablename__ = "sports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport_key: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    league: Mapped[str] = mapped_column(String(50))
    display_name: Mapped[str] = mapped_column(String(100))


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    team_key: Mapped[str] = mapped_column(String(100), index=True)
    display_name: Mapped[str] = mapped_column(String(200))


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    player_key: Mapped[str] = mapped_column(String(200), index=True)
    display_name: Mapped[str] = mapped_column(String(200))
    team: Mapped[str | None] = mapped_column(String(100), nullable=True)


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    event_id: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    home_team: Mapped[str | None] = mapped_column(String(200), nullable=True)
    away_team: Mapped[str | None] = mapped_column(String(200), nullable=True)
    game_start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class OddsSnapshot(Base):
    __tablename__ = "odds_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    event_id: Mapped[str] = mapped_column(String(200), index=True)
    game_start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sportsbook: Mapped[str] = mapped_column(String(100), index=True)
    market: Mapped[str] = mapped_column(String(100), index=True)
    market_category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    player_name: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    team: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    opponent: Mapped[str | None] = mapped_column(String(100), nullable=True)
    selection: Mapped[str | None] = mapped_column(String(200), nullable=True)
    side: Mapped[str | None] = mapped_column(String(50), nullable=True)
    line: Mapped[float | None] = mapped_column(Float, nullable=True)
    odds_american: Mapped[int | None] = mapped_column(Integer, nullable=True)
    implied_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    no_vig_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    raw_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    market: Mapped[str] = mapped_column(String(100), index=True)
    version: Mapped[str] = mapped_column(String(100))
    artifact_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    event_id: Mapped[str] = mapped_column(String(200), index=True)
    game_start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    player_name: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    team: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    opponent: Mapped[str | None] = mapped_column(String(100), nullable=True)
    market: Mapped[str] = mapped_column(String(100), index=True)
    sportsbook: Mapped[str | None] = mapped_column(String(100), nullable=True)
    selection: Mapped[str | None] = mapped_column(String(200), nullable=True)
    line: Mapped[float | None] = mapped_column(Float, nullable=True)
    odds_american: Mapped[int | None] = mapped_column(Integer, nullable=True)
    projected_mean: Mapped[float | None] = mapped_column(Float, nullable=True)
    projected_std: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    implied_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    no_vig_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    edge: Mapped[float | None] = mapped_column(Float, nullable=True)
    expected_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    kelly_fraction: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    recommendation: Mapped[str | None] = mapped_column(String(100), nullable=True)
    explanation: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class Result(Base):
    __tablename__ = "results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    prediction_id: Mapped[int | None] = mapped_column(ForeignKey("predictions.id"), nullable=True)
    sport: Mapped[str] = mapped_column(String(50), index=True)
    event_id: Mapped[str] = mapped_column(String(200), index=True)
    player_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    market: Mapped[str] = mapped_column(String(100), index=True)
    result_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    line: Mapped[float | None] = mapped_column(Float, nullable=True)
    odds_american: Mapped[int | None] = mapped_column(Integer, nullable=True)
    won: Mapped[bool] = mapped_column(Boolean, default=False)
    push: Mapped[bool] = mapped_column(Boolean, default=False)
    profit_loss: Mapped[float | None] = mapped_column(Float, nullable=True)
    closing_line: Mapped[float | None] = mapped_column(Float, nullable=True)
    closing_odds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    closing_line_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
