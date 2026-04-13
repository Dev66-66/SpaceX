"""Pydantic-схемы для валидации ответов SpaceX API v4."""

from __future__ import annotations
from typing import Any, Optional
from pydantic import BaseModel, field_validator


class Fairings(BaseModel):
    reused: Optional[bool]
    recovery_attempt: Optional[bool]
    recovered: Optional[bool]
    ships: list


class Links(BaseModel):
    patch: dict
    reddit: dict
    flickr: dict
    presskit: Optional[str]
    webcast: Optional[str]
    youtube_id: Optional[str]
    article: Optional[str]
    wikipedia: Optional[str]


class Core(BaseModel):
    core: Optional[str]
    flight: Optional[int]
    gridfins: Optional[bool]
    legs: Optional[bool]
    reused: Optional[bool]
    landing_attempt: Optional[bool]
    landing_success: Optional[bool]
    landing_type: Optional[str]
    landpad: Optional[str]


class FirstStage(BaseModel):
    cores: list[Core]


class SecondStage(BaseModel):
    payloads: list[str]


class Rocket(BaseModel):
    first_stage: FirstStage
    second_stage: SecondStage


class LaunchSchema(BaseModel):
    """Схема одного запуска SpaceX."""
    id: str
    name: str
    date_utc: str
    date_unix: int
    date_local: str
    date_precision: str
    upcoming: bool
    success: Optional[bool]
    details: Optional[str]
    rocket: str
    launchpad: str
    flight_number: int
    fairings: Optional[Fairings]
    links: Links
    cores: list[Core]
    payloads: list[str]
    capsules: list
    crew: list
    ships: list

    @field_validator("flight_number")
    @classmethod
    def flight_number_positive(cls, v):
        assert v > 0, "flight_number должен быть положительным"
        return v

    @field_validator("date_precision")
    @classmethod
    def valid_precision(cls, v):
        allowed = {"half", "quarter", "year", "month", "day", "hour"}
        assert v in allowed, f"date_precision должен быть из {allowed}"
        return v


class LaunchListItem(BaseModel):
    """Облегчённая схема для элемента в списке запусков."""
    id: str
    name: str
    date_utc: str
    flight_number: int
    upcoming: bool
    success: Optional[bool]


class RocketSchema(BaseModel):
    """Схема ракеты."""
    id: str
    name: str
    type: str
    active: bool
    stages: int
    boosters: int
    cost_per_launch: int
    success_rate_pct: int
    first_flight: str
    country: str
    company: str
    height: dict
    diameter: dict
    mass: dict
    payload_weights: list
    description: str

    @field_validator("stages")
    @classmethod
    def stages_positive(cls, v):
        assert v > 0, "stages должен быть положительным"
        return v


class LaunchpadSchema(BaseModel):
    """Схема стартовой площадки."""
    id: str
    name: str
    full_name: str
    status: str
    locality: str
    region: str
    latitude: float
    longitude: float
    launch_attempts: int
    launch_successes: int

    @field_validator("status")
    @classmethod
    def valid_status(cls, v):
        allowed = {"active", "inactive", "unknown", "retired", "lost", "under construction"}
        assert v in allowed, f"status должен быть из {allowed}"
        return v


class ErrorResponse(BaseModel):
    """Общая схема ошибки."""
    error: Optional[str] = None
    message: Optional[str] = None
