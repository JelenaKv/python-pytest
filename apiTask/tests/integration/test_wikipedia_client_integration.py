import pytest
from clients.wikipedia_client import WikipediaClient
from models import WikipediaSummary
from exceptions import CityNotFoundError, AmbiguousCityError


@pytest.fixture(scope="module")
def client():
    return WikipediaClient()


@pytest.mark.integration
def test_known_city_returns_wikipedia_summary(client):
    result = client.get_summary("Zagreb")

    assert isinstance(result, WikipediaSummary)
    assert result.title
    assert result.extract
    assert len(result.extract) > 10


@pytest.mark.integration
def test_multiword_city_returns_summary(client):
    result = client.get_summary("Slavonski Brod")

    assert isinstance(result, WikipediaSummary)
    assert result.extract


@pytest.mark.integration
def test_unicode_city_returns_summary(client):
    result = client.get_summary("São Paulo")

    assert isinstance(result, WikipediaSummary)
    assert result.extract


@pytest.mark.integration
def test_nonexistent_city_raises_city_not_found(client):
    with pytest.raises(CityNotFoundError):
        client.get_summary("asdasdsadas")


@pytest.mark.integration
def test_ambiguous_term_raises_ambiguous_city(client):
    with pytest.raises(AmbiguousCityError):
        client.get_summary("Springfield")