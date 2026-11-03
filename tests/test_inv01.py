import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from suppliers.kessler import extract

PACK = Path(__file__).resolve().parent.parent / "pack"


def extract_inv01():
    # Round-trip through JSON so we test exactly what extract.py writes.
    return json.loads(json.dumps(extract(PACK / "INV-01_RE-2026-10418.pdf")))


def test_inv01_matches_expected_output():
    expected = json.loads((PACK / "INV-01_expected_output.json").read_text(encoding="utf-8"))
    assert extract_inv01() == expected


def test_inv01_validates_against_schema():
    schema = json.loads((PACK / "output_schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(extract_inv01())


def test_format_checker_rejects_bad_date():
    # Guards that date formats are really enforced, not silently ignored.
    schema = json.loads((PACK / "output_schema.json").read_text(encoding="utf-8"))
    bad = extract_inv01()
    bad["document_date"] = "06.10.2026"
    assert not Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(bad)
