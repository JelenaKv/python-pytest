import pytest
from unittest.mock import MagicMock
from services.city_info_service import CityInfoService
from models import WikipediaSummary, WeatherInfo
from exceptions import (
    ValidationError,
    CityNotFoundError,
    AmbiguousCityError,
    WikipediaClientError,
    WeatherClientError,
    WeatherUnauthorizedError,
    WeatherRateLimitError,
)
@pytest.mark.unit
def make_service(wiki_response=None, weather_response=None):
    wiki = MagicMock()
    weather = MagicMock()
    if wiki_response:
        wiki.get_summary.return_value = wiki_response
    if weather_response:
        weather.get_weather.return_value = weather_response
    return CityInfoService(wiki, weather), wiki, weather

@pytest.mark.unit
def default_wiki():
    return WikipediaSummary(title="Zagreb", extract="Zagreb is the capital of Croatia.", page_type="standard")

@pytest.mark.unit
def default_weather():
    return WeatherInfo(city="Zagreb", temperature_celsius=20.0)

@pytest.mark.unit
def test_returns_200_and_assembled_city_info_for_single_word_city():
    service, _, _ = make_service(default_wiki(), default_weather())
    result = service.get_city_info("Zagreb")

    assert result.status_code == 200
    assert result.message == "Success"
    assert result.data.city == "Zagreb"
    assert result.data.summary == "Zagreb is the capital of Croatia."
    assert result.data.temperature_celsius == 20.0

@pytest.mark.unit
def test_returns_200_for_multiword_city():
    wiki = WikipediaSummary(title="New York", extract="New York is a city.", page_type="standard")
    weather = WeatherInfo(city="New York", temperature_celsius=15.0)
    service, mock_wiki, mock_weather = make_service(wiki, weather)

    result = service.get_city_info("New York")

    assert result.status_code == 200
    assert result.data.city == "New York"
    mock_wiki.get_summary.assert_called_once_with("New York")
    mock_weather.get_weather.assert_called_once_with("New York")

@pytest.mark.unit
def test_returns_200_for_unicode_city():
    wiki = WikipediaSummary(title="São Paulo", extract="São Paulo is a city in Brazil.", page_type="standard")
    weather = WeatherInfo(city="São Paulo", temperature_celsius=25.0)
    service, _, _ = make_service(wiki, weather)

    result = service.get_city_info("São Paulo")

    assert result.status_code == 200
    assert result.data.city == "São Paulo"

@pytest.mark.unit
def test_uses_validated_trimmed_city_in_downstream_calls():
    service, mock_wiki, mock_weather = make_service(default_wiki(), default_weather())

    service.get_city_info("  Zagreb  ")

    mock_wiki.get_summary.assert_called_once_with("Zagreb")
    mock_weather.get_weather.assert_called_once_with("Zagreb")

@pytest.mark.unit
def test_returns_400_for_non_string_input():
    service, mock_wiki, mock_weather = make_service()

    result = service.get_city_info(123)

    assert result.status_code == 400
    assert result.message == "City must be a string"
    assert result.data is None
    mock_wiki.get_summary.assert_not_called()
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_returns_400_for_empty_string():
    service, mock_wiki, mock_weather = make_service()

    result = service.get_city_info("")

    assert result.status_code == 400
    assert result.data is None
    mock_wiki.get_summary.assert_not_called()
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_returns_400_for_whitespace_only():
    service, mock_wiki, mock_weather = make_service()

    result = service.get_city_info("   ")

    assert result.status_code == 400
    assert result.data is None
    mock_wiki.get_summary.assert_not_called()
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_returns_400_for_special_characters_only():
    service, mock_wiki, mock_weather = make_service()

    result = service.get_city_info("!!!")

    assert result.status_code == 400
    assert result.data is None
    mock_wiki.get_summary.assert_not_called()
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_maps_wikipedia_city_not_found_to_404():
    service, _, mock_weather = make_service()
    service.wikipedia_client.get_summary.side_effect = CityNotFoundError("City not found")

    result = service.get_city_info("Unknowncity")

    assert result.status_code == 404
    assert result.data is None
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_maps_wikipedia_ambiguous_city_to_409():
    service, _, mock_weather = make_service()
    service.wikipedia_client.get_summary.side_effect = AmbiguousCityError("Ambiguous city")

    result = service.get_city_info("Springfield")

    assert result.status_code == 409
    assert result.data is None
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_maps_wikipedia_client_error_to_500():
    service, _, mock_weather = make_service()
    service.wikipedia_client.get_summary.side_effect = WikipediaClientError("Wikipedia error")

    result = service.get_city_info("Zagreb")

    assert result.status_code == 500
    assert result.data is None
    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_maps_weather_unauthorized_to_401():
    service, _, _ = make_service(wiki_response=default_wiki())
    service.weather_client.get_weather.side_effect = WeatherUnauthorizedError("Unauthorized")

    result = service.get_city_info("Zagreb")

    assert result.status_code == 401
    assert result.data is None

@pytest.mark.unit
def test_maps_weather_rate_limit_to_429():
    service, _, _ = make_service(wiki_response=default_wiki())
    service.weather_client.get_weather.side_effect = WeatherRateLimitError("Rate limit")

    result = service.get_city_info("Zagreb")

    assert result.status_code == 429
    assert result.data is None

@pytest.mark.unit
def test_maps_weather_client_error_to_500():
    service, _, _ = make_service(wiki_response=default_wiki())
    service.weather_client.get_weather.side_effect = WeatherClientError("Weather error")

    result = service.get_city_info("Zagreb")

    assert result.status_code == 500
    assert result.data is None

@pytest.mark.unit
def test_maps_weather_city_not_found_to_404():
    service, _, _ = make_service(wiki_response=default_wiki())
    service.weather_client.get_weather.side_effect = CityNotFoundError("City not found")

    result = service.get_city_info("Zagreb")

    assert result.status_code == 404
    assert result.data is None

@pytest.mark.unit
def test_does_not_call_wikipedia_when_validation_fails():
    service, mock_wiki, _ = make_service()

    service.get_city_info("")

    mock_wiki.get_summary.assert_not_called()

@pytest.mark.unit
def test_does_not_call_weather_when_wikipedia_fails():
    service, _, mock_weather = make_service()
    service.wikipedia_client.get_summary.side_effect = WikipediaClientError("error")

    service.get_city_info("Zagreb")

    mock_weather.get_weather.assert_not_called()

@pytest.mark.unit
def test_calls_both_clients_exactly_once_on_success():
    service, mock_wiki, mock_weather = make_service(default_wiki(), default_weather())

    service.get_city_info("Zagreb")

    mock_wiki.get_summary.assert_called_once()
    mock_weather.get_weather.assert_called_once()

@pytest.mark.unit
def test_passes_validated_city_string_to_both_clients():
    service, mock_wiki, mock_weather = make_service(default_wiki(), default_weather())

    service.get_city_info("  Zagreb  ")

    mock_wiki.get_summary.assert_called_once_with("Zagreb")
    mock_weather.get_weather.assert_called_once_with("Zagreb")


@pytest.mark.parametrize("side_effect, expected_status", [
    (ValidationError("City must be a string"),    400),
    (CityNotFoundError("Not found"),              404),
    (AmbiguousCityError("Ambiguous"),             409),
    (WeatherUnauthorizedError("Unauthorized"),    401),
    (WeatherRateLimitError("Rate limit"),         429),
    (WikipediaClientError("Wiki error"),          500),
    (WeatherClientError("Weather error"),         500),
])
@pytest.mark.unit
def test_returns_data_none_for_all_error_scenarios(side_effect, expected_status):
    service, _, _ = make_service(wiki_response=default_wiki())
    if isinstance(side_effect, (CityNotFoundError, AmbiguousCityError, WikipediaClientError)):
        service.wikipedia_client.get_summary.side_effect = side_effect
    elif isinstance(side_effect, (WeatherUnauthorizedError, WeatherRateLimitError, WeatherClientError)):
        service.weather_client.get_weather.side_effect = side_effect
    else:
        result = service.get_city_info(123)
        assert result.data is None
        assert result.status_code == 400
        assert isinstance(result.status_code, int)
        assert result.message
        return

    result = service.get_city_info("Zagreb")
    assert result.data is None
    assert result.status_code == expected_status
    assert isinstance(result.status_code, int)
    assert result.message