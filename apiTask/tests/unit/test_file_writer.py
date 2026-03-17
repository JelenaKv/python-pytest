import pytest
from file_writer import write_city_file

@pytest.mark.unit
def test_creates_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    filename = write_city_file("Zagreb", "Some summary.", 20.0)

    assert (tmp_path / filename).exists()

@pytest.mark.unit
def test_multiword_city_filename(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    filename = write_city_file("New York", "Some summary.", 20.0)

    assert filename == "New_York.txt"
    assert (tmp_path / filename).exists()


@pytest.mark.unit
def test_utf8_encoding(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    filename = write_city_file("Zagreb", "Grad s posebnim znakovima: šđčćž.", 20.0)

    content = (tmp_path / filename).read_text(encoding="utf-8")
    assert "šđčćž" in content


@pytest.mark.unit
def test_content_wrapped_at_75_chars(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    long_summary = "word " * 50

    filename = write_city_file("Zagreb", long_summary, 20.0)

    content = (tmp_path / filename).read_text(encoding="utf-8")
    summary_lines = content.split("\n\n")[0].splitlines()
    for line in summary_lines:
        assert len(line) <= 75, f"Linija predugačka ({len(line)} znakova): {line}"

@pytest.mark.unit
def test_unicode_city_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    filename = write_city_file("Zürich", "Some summary.", 20.0)

    assert filename == "Zürich.txt"
    assert (tmp_path / filename).exists()

@pytest.mark.unit
def test_custom_wrap_width(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    long_summary = "word " * 50

    filename = write_city_file("Zagreb", long_summary, 20.0, width=40)

    content = (tmp_path / filename).read_text(encoding="utf-8")
    summary_lines = content.split("\n\n")[0].splitlines()
    for line in summary_lines:
        assert len(line) <= 40, f"Linija predugačka ({len(line)} znakova): {line}"

@pytest.mark.unit
def test_strips_whitespace_from_city(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    filename = write_city_file("  Zagreb  ", "Some summary.", 20.0)

    assert filename == "Zagreb.txt"
    assert (tmp_path / filename).exists()


@pytest.mark.unit
def test_temperature_written_to_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    filename = write_city_file("Zagreb", "Some summary.", 20.0)

    content = (tmp_path / filename).read_text(encoding="utf-8")
    assert "Current temperature in Zagreb is 20.0 degrees Celsius." in content