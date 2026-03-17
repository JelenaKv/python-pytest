class ValidationError(Exception):
    pass


class CityNotFoundError(Exception):
    pass


class AmbiguousCityError(Exception):
    pass


class WikipediaClientError(Exception):
    pass


class WeatherClientError(Exception):
    pass


class WeatherUnauthorizedError(WeatherClientError):
    pass


class WeatherRateLimitError(WeatherClientError):
    pass