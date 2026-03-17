import os

import requests
from dotenv import load_dotenv

from models import WeatherInfo
from exceptions import (
    CityNotFoundError,
    WeatherClientError,
    WeatherUnauthorizedError,
    WeatherRateLimitError,
)

load_dotenv()


class WeatherClient:
    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")

    def get_weather(self, city: str) -> WeatherInfo:
        if not self.api_key:
            raise WeatherUnauthorizedError("Missing OPENWEATHER_API_KEY")

        params = {
            "q": city,
            "appid": self.api_key,
        }

        response = requests.get(self.BASE_URL, params=params, timeout=10)

        if response.status_code == 401:
            raise WeatherUnauthorizedError("Invalid or missing API key")

        if response.status_code == 404:
            raise CityNotFoundError("City not found")

        if response.status_code == 429:
            raise WeatherRateLimitError("Weather API rate limit exceeded")

        if response.status_code in (500, 502, 503):
            raise WeatherClientError("Weather API server error")

        if response.status_code != 200:
            raise WeatherClientError(
                f"Unexpected Weather API response {response.status_code}"
            )

        try:
            data = response.json()
            city_name = data["name"]
            temperature_kelvin = data["main"]["temp"]
        except (ValueError, KeyError, TypeError):
            raise WeatherClientError("Invalid weather API response")

        temperature_celsius = round(temperature_kelvin - 273.15, 2)

        return WeatherInfo(
            city=city_name,
            temperature_celsius=temperature_celsius,
        )