import pytest
from clients.weather_client import WeatherClient
from models import WeatherInfo
from exceptions import CityNotFoundError


@pytest.fixture(scope="module")
def client():
    return WeatherClient()


@pytest.mark.integration
def test_known_city_returns_weather_info(client):
    result = client.get_weather("Zagreb")

    assert isinstance(result, WeatherInfo)
    assert result.city
    assert isinstance(result.temperature_celsius, float)


@pytest.mark.integration
def test_temperature_is_realistic(client):
    result = client.get_weather("Zagreb")

    assert -15 < result.temperature_celsius < 45


@pytest.mark.integration
def test_multiword_city_returns_weather(client):
    result = client.get_weather("Slavonski Brod")

    assert isinstance(result, WeatherInfo)
    assert result.temperature_celsius is not None


@pytest.mark.integration
def test_unicode_city_returns_weather(client):
    result = client.get_weather("São Paulo")

    assert isinstance(result, WeatherInfo)


@pytest.mark.integration
def test_nonexistent_city_raises_city_not_found(client):
    with pytest.raises(CityNotFoundError):
        client.get_weather("asdasdsadas")