from dataclasses import dataclass
from typing import Optional


@dataclass
class CityInfo:
    city: str
    summary: str
    temperature_celsius: float


@dataclass
class ServiceResult:
    status_code: int
    message: str
    data: Optional[CityInfo] = None


@dataclass
class WikipediaSummary:
    title: str
    extract: str
    page_type: Optional[str] = None


@dataclass
class WeatherInfo:
    city: str
    temperature_celsius: float