import pytest
from unittest.mock import patch, MagicMock
from clients.weather_client import WeatherClient
from exceptions import (
    CityNotFoundError,
    WeatherClientError,
    WeatherUnauthorizedError,
    WeatherRateLimitError,
)

VALID_WEATHER_RESPONSE = {
    "name": "Zagreb",
    "main": {"temp": 293.15},  # 20.0°C
}


def make_mock_response(status_code, json_data=None):
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = json_data or {}
    return mock


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-api-key")
    return WeatherClient()


@pytest.mark.unit
def test_get_weather_returns_weather_info_on_200(client):
    mock_response = make_mock_response(200, VALID_WEATHER_RESPONSE)

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        result = client.get_weather("Zagreb")

    assert result.city == "Zagreb"
    assert result.temperature_celsius == 20.0


@pytest.mark.unit
def test_get_weather_raises_when_api_key_missing(monkeypatch):
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    client = WeatherClient()

    with pytest.raises(WeatherUnauthorizedError, match="Missing"):
        client.get_weather("Zagreb")


@pytest.mark.unit
def test_get_weather_raises_401(client):
    mock_response = make_mock_response(401)

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(WeatherUnauthorizedError):
            client.get_weather("Zagreb")


@pytest.mark.unit
def test_get_weather_raises_404(client):
    mock_response = make_mock_response(404)

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(CityNotFoundError):
            client.get_weather("Xyzabc123")


@pytest.mark.unit
def test_get_weather_raises_429(client):
    mock_response = make_mock_response(429)

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(WeatherRateLimitError):
            client.get_weather("Zagreb")


@pytest.mark.unit
@pytest.mark.parametrize("status_code", [500, 502, 503])
def test_get_weather_raises_5xx(client, status_code):
    mock_response = make_mock_response(status_code)

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(WeatherClientError):
            client.get_weather("Zagreb")


@pytest.mark.unit
def test_get_weather_raises_on_unexpected_status_code(client):
    mock_response = make_mock_response(418)

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(WeatherClientError, match="418"):
            client.get_weather("Zagreb")


@pytest.mark.unit
def test_get_weather_calls_requests_with_expected_params(client):
    mock_response = make_mock_response(200, VALID_WEATHER_RESPONSE)

    with patch("clients.weather_client.requests.get", return_value=mock_response) as mock_get:
        client.get_weather("Zagreb")

    mock_get.assert_called_once_with(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"q": "Zagreb", "appid": "test-api-key"},
        timeout=10,
    )


@pytest.mark.unit
def test_get_weather_handles_missing_main_in_json(client):
    mock_response = make_mock_response(200, {"name": "Zagreb"})

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(WeatherClientError, match="Invalid weather API response"):
            client.get_weather("Zagreb")


@pytest.mark.unit
def test_get_weather_handles_missing_temp_in_json(client):
    mock_response = make_mock_response(200, {"name": "Zagreb", "main": {}})

    with patch("clients.weather_client.requests.get", return_value=mock_response):
        with pytest.raises(WeatherClientError, match="Invalid weather API response"):
            client.get_weather("Zagreb")