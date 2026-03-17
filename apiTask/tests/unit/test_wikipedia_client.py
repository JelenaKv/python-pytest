import pytest
from unittest.mock import patch, MagicMock
from clients.wikipedia_client import WikipediaClient
from models import WikipediaSummary
from exceptions import CityNotFoundError, AmbiguousCityError, WikipediaClientError


def make_mock_response(status_code, json_data=None):
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = json_data or {}
    mock.text = str(json_data or {})
    return mock


@pytest.fixture
def client():
    return WikipediaClient()


@pytest.mark.unit
def test_get_summary_ok(client):
    mock_response = make_mock_response(200, {
        "title": "Zagreb",
        "extract": "Zagreb is the capital of Croatia.",
        "type": "standard"
    })

    with patch("clients.wikipedia_client.requests.get", return_value=mock_response):
        result = client.get_summary("Zagreb")

    assert result.title == "Zagreb"
    assert result.extract == "Zagreb is the capital of Croatia."
    assert result.page_type == "standard"


@pytest.mark.unit
def test_get_summary_maps_all_fields(client):
    mock_response = make_mock_response(200, {
        "title": "Zagreb",
        "extract": "Zagreb is the capital of Croatia.",
        "type": "standard"
    })

    with patch("clients.wikipedia_client.requests.get", return_value=mock_response):
        result = client.get_summary("Zagreb")

    assert isinstance(result, WikipediaSummary)
    assert result.title == "Zagreb"
    assert result.extract == "Zagreb is the capital of Croatia."
    assert result.page_type == "standard"


@pytest.mark.unit
def test_get_summary_page_type_none_when_missing(client):
    mock_response = make_mock_response(200, {
        "title": "Zagreb",
        "extract": "Zagreb is the capital of Croatia.",
    })

    with patch("clients.wikipedia_client.requests.get", return_value=mock_response):
        result = client.get_summary("Zagreb")

    assert result.page_type is None


@pytest.mark.unit
def test_get_summary_404_raises(client):
    mock_response = make_mock_response(404)

    with patch("clients.wikipedia_client.requests.get", return_value=mock_response):
        with pytest.raises(CityNotFoundError):
            client.get_summary("Xyzabc123")


@pytest.mark.unit
def test_get_summary_disambiguation_raises(client):
    mock_response = make_mock_response(200, {
        "title": "Springfield",
        "extract": "Springfield may refer to...",
        "type": "disambiguation"
    })

    with patch("clients.wikipedia_client.requests.get", return_value=mock_response):
        with pytest.raises(AmbiguousCityError):
            client.get_summary("Springfield")


@pytest.mark.unit
def test_get_summary_500_raises(client):
    mock_response = make_mock_response(500)

    with patch("clients.wikipedia_client.requests.get", return_value=mock_response):
        with pytest.raises(WikipediaClientError):
            client.get_summary("Zagreb")