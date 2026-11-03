import pytest

from core.dates import parse_de_date
from core.numbers import parse_de_number


@pytest.mark.parametrize("text, expected", [
    ("1.234,56", 1234.56),
    ("1.000", 1000.0),
    ("12,5", 12.5),
    ("225,80-", -225.80),
])
def test_parse_de_number(text, expected):
    assert parse_de_number(text) == expected


def test_parse_de_date_valid():
    assert parse_de_date("06.10.2026") == "2026-10-06"


def test_parse_de_date_invalid_raises():
    with pytest.raises(ValueError):
        parse_de_date("31.02.2026")
