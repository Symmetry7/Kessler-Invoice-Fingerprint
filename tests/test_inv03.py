import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from suppliers.kessler import extract

PACK = Path(__file__).resolve().parent.parent / "pack"

# Values transcribed by hand from the PDF words (pdfplumber dump), not from extractor output.
EXPECTED = {
    "document_type": "credit_note",
    "document_number": "GS-2026-00872",
    "document_date": "2026-10-12",
    "service_date": None,
    "due_date": None,
    "currency": "EUR",
    "supplier": {"name": "Kessler Industrietechnik GmbH", "vat_id": "DE287364519"},
    "buyer": {
        "name": "Rheinwerk Anlagenbau AG",
        "street": "Hafenstraße 88",
        "postal_code": "47119",
        "city": "Duisburg",
        "customer_number": "40217",
    },
    "order_reference": "4500092977",
    "delivery_note_number": "LS-58733",
    "referenced_invoice": "RE-2026-10133",
    "line_items": [
        {
            "position": 1,
            "article_number": "KI-31009",
            "description": "Linearführungswagen HGH25CA Rücksendung lt. RMA-2026-0388, Transportschaden",
            "quantity": 2,
            "unit": "Stk",
            "unit_price": 112.90,
            "price_unit": 1,
            "discount_percent": None,
            "line_total": -225.80,
            "vat_rate": 19,
        },
        {
            "position": 2,
            "article_number": "KI-63310",
            "description": 'Hydraulikschlauch 2SN DN10 1/2" Mengendifferenz Lieferung LS-58733',
            "quantity": 12.5,
            "unit": "m",
            "unit_price": 12.40,
            "price_unit": 1,
            "discount_percent": None,
            "line_total": -155.00,
            "vat_rate": 19,
        },
        {
            "position": 3,
            "article_number": "KI-20844",
            "description": "Sechskantmutter DIN 934 M10 8 verz. falsche Festigkeitsklasse geliefert",
            "quantity": 500,
            "unit": "Stk",
            "unit_price": 3.85,
            "price_unit": 100,
            "discount_percent": None,
            "line_total": -19.25,
            "vat_rate": 19,
        },
    ],
    "totals": {
        "net_by_vat_rate": {"19": -400.05},
        "vat_by_vat_rate": {"19": -76.01},
        "net_total": -400.05,
        "vat_total": -76.01,
        "gross_total": -476.06,
    },
    "cash_discount": None,
}


def extract_inv03():
    # Round-trip through JSON so we test exactly what extract.py writes.
    return json.loads(json.dumps(extract(PACK / "INV-03_GS-2026-00872.pdf")))


def test_inv03_matches_values_from_pdf():
    assert extract_inv03() == EXPECTED


def test_inv03_validates_against_schema():
    schema = json.loads((PACK / "output_schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(extract_inv03())
