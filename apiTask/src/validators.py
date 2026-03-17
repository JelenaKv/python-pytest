import re
from exceptions import ValidationError


def validate_search_term(search_term: str) -> str:
    if not isinstance(search_term, str):
        raise ValidationError("City must be a string")

    cleaned = search_term.strip()

    if cleaned == "":
        raise ValidationError("City cannot be empty")

    if not re.search(r"[^\W\d_]", cleaned, re.UNICODE):
        raise ValidationError("City name must contain letters")

    if not re.fullmatch(r"[^\W\d_]+(?:[ -][^\W\d_]+)*", cleaned, re.UNICODE):
        raise ValidationError("City name contains invalid characters")

    return cleaned