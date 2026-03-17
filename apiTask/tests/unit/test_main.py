import pytest
from unittest.mock import MagicMock
from models import CityInfo, ServiceResult
from main import main


def make_city_info(city="Zagreb", summary="Zagreb is the capital of Croatia.", temp=20.0):
    return CityInfo(city=city, summary=summary, temperature_celsius=temp)


@pytest.fixture
def mock_service():
    return MagicMock()


@pytest.mark.unit
def test_main_prints_file_created_on_success(capsys, monkeypatch, tmp_path, mock_service):
    mock_service.get_city_info.return_value = ServiceResult(200, "Success", data=make_city_info())
    mock_writer = MagicMock(return_value="Zagreb.txt")

    monkeypatch.setattr("sys.argv", ["main", "Zagreb"])
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as exc:
        main(service=mock_service, writer=mock_writer)

    assert exc.value.code == 0
    assert "File created: Zagreb.txt" in capsys.readouterr().out


@pytest.mark.unit
def test_main_prints_error_on_failure(capsys, monkeypatch, mock_service):
    mock_service.get_city_info.return_value = ServiceResult(404, "City not found")

    monkeypatch.setattr("sys.argv", ["main", "asdasdada"])

    with pytest.raises(SystemExit) as exc:
        main(service=mock_service)

    assert exc.value.code == 1
    assert "Error 404: City not found" in capsys.readouterr().out


@pytest.mark.unit
def test_main_joins_multiword_city(capsys, monkeypatch, tmp_path, mock_service):
    mock_service.get_city_info.return_value = ServiceResult(200, "Success", data=make_city_info(city="New York"))
    mock_writer = MagicMock(return_value="New_York.txt")

    monkeypatch.setattr("sys.argv", ["main", "New", "York"])
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as exc:
        main(service=mock_service, writer=mock_writer)

    assert exc.value.code == 0
    mock_service.get_city_info.assert_called_once_with("New York")
    mock_writer.assert_called_once_with("New York", make_city_info(city="New York").summary, make_city_info(city="New York").temperature_celsius)