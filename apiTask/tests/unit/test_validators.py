import pytest
from validators import validate_search_term
from exceptions import ValidationError


@pytest.mark.unit
def test_string_ok():
    assert validate_search_term("Zagreb") == "Zagreb"

@pytest.mark.unit
def test_multiword_string_ok():
    assert validate_search_term("New York") == "New York"

@pytest.mark.unit
def test_unicode_ok():
    assert validate_search_term("Zürich") == "Zürich"

@pytest.mark.unit
def test_city_with_hyphen_ok():
    assert validate_search_term("Clermont-Ferrand") == "Clermont-Ferrand"

@pytest.mark.unit
def test_strips_whitespace():
    assert validate_search_term("  Zagreb  ") == "Zagreb"

@pytest.mark.unit
def test_empty_string_raises():
    with pytest.raises(ValidationError, match="empty"):
        validate_search_term("")

@pytest.mark.unit
def test_whitespace_only_raises():
    with pytest.raises(ValidationError, match="empty"):
        validate_search_term("   ")

@pytest.mark.unit
def test_special_chars_only_raises():
    with pytest.raises(ValidationError, match="letters"):
        validate_search_term("!@#$%")

@pytest.mark.unit
def test_digits_only_raises():
    with pytest.raises(ValidationError, match="letters"):
        validate_search_term("12345")

@pytest.mark.unit
def test_non_string_raises():
    with pytest.raises(ValidationError, match="string"):
        validate_search_term(123)

@pytest.mark.unit
def test_city_with_numbers_raises():
    with pytest.raises(ValidationError, match="invalid characters"):
        validate_search_term("Zagreb2")

@pytest.mark.unit
def test_city_with_special_chars_raises():
    with pytest.raises(ValidationError, match="invalid characters"):
        validate_search_term("Zagreb!")