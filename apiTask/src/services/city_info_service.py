from models import CityInfo, ServiceResult
from validators import validate_search_term
from exceptions import (
    ValidationError,
    CityNotFoundError,
    AmbiguousCityError,
    WikipediaClientError,
    WeatherClientError,
    WeatherUnauthorizedError,
    WeatherRateLimitError,
)

class CityInfoService:
    def __init__(self, wikipedia_client, weather_client):
        self.wikipedia_client = wikipedia_client
        self.weather_client = weather_client

    def get_city_info(self, search_term: str) -> ServiceResult:
        try:
            validated_city = validate_search_term(search_term)

            wiki_summary = self.wikipedia_client.get_summary(validated_city)
            weather = self.weather_client.get_weather(validated_city)

            city_info = CityInfo(
                city=validated_city,
                summary=wiki_summary.extract,
                temperature_celsius=weather.temperature_celsius,
            )

            return ServiceResult(
                status_code=200,
                message="Success",
                data=city_info,
            )

        except ValidationError as e:
            return ServiceResult(status_code=400, message=str(e))

        except CityNotFoundError as e:
            return ServiceResult(status_code=404, message=str(e))

        except AmbiguousCityError as e:
            return ServiceResult(status_code=409, message=str(e))

        except WeatherUnauthorizedError as e:
            return ServiceResult(status_code=401, message=str(e))

        except WeatherRateLimitError as e:
            return ServiceResult(status_code=429, message=str(e))

        except (WikipediaClientError, WeatherClientError) as e:
            return ServiceResult(status_code=500, message=str(e))