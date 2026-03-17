import pytest
from models import WeatherInfo


@pytest.mark.unit
def test_weatherinfo_stores_city():
    weather = WeatherInfo(city="Zagreb", temperature_celsius=20.0)
    assert weather.city == "Zagreb"


@pytest.mark.unit
def test_weatherinfo_stores_temperature():
    weather = WeatherInfo(city="Zagreb", temperature_celsius=20.0)
    assert weather.temperature_celsius == 20.0


@pytest.mark.unit
def test_weatherinfo_stores_negative_temperature():
    weather = WeatherInfo(city="Zagreb", temperature_celsius=-10.0)
    assert weather.temperature_celsius == -10.0