import json
from decimal import Decimal
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from suppliers.kessler import extract
from suppliers.kessler.layout_classic import read_cash_discount

PACK = Path(__file__).resolve().parent.parent / "pack"
PDF = PACK / "INV-04_RE-2026-10457.pdf"

# Values transcribed by hand from the PDF words (pdfplumber dump), not from extractor output.
# (position, article_number, description incl. notes, quantity, unit, unit_price, price_unit, discount_percent, line_total, vat_rate)
ITEMS = [
    (1, "KI-31044", "Profilschiene HGR25 L=1500 mm Zuschnitt auf Maß, Toleranz ±0,5 mm", 4, "Stk", 96.30, 1, None, 385.20, 19),
    (2, "KI-31009", "Linearführungswagen HGH25CA", 8, "Stk", 112.90, 1, 5, 858.04, 19),
    (3, "KI-20811", "Sechskantschraube DIN 933 M10x40 8.8 verz.", 1000, "Stk", 14.60, 100, None, 146.00, 19),
    (4, "KI-20902", "Scheibe DIN 125 A 10,5 St verz.", 1000, "Stk", 1.95, 100, None, 19.50, 19),
    (5, "KI-88120", "Kabelkanal 60x60 grau", 37.5, "m", 7.20, 1, None, 270.00, 19),
    (6, "KI-63377", "Pressfitting DKOL M18x1,5 12L", 24, "Stk", 6.75, 1, None, 162.00, 19),
    # Printed 1.284,52; 26 x 48,02 is 1.248,52. Extracted as printed, the validator reports it.
    (7, "KI-71004", "Zahnriemen HTD 8M-1200-30 Charge 2026-131", 26, "Stk", 48.02, 1, None, 1284.52, 19),
    (8, "KI-77002", "Schmierfett Lithium EP2 400g Kartusche", 36, "Stk", 9.85, 1, 10, 319.14, 19),
    (9, "KI-40118", "Rillenkugellager 6206-2Z", 40, "Stk", 10.90, 1, 3, 422.92, 19),
    (10, "KI-55219", "Spannelement Typ RFN 7012 40x65", 6, "Stk", 38.15, 1, None, 228.90, 19),
    (11, "KI-63310", 'Hydraulikschlauch 2SN DN10 1/2" lt. Ihrer Anfrage vom 11.09.2026', 50, "m", 12.40, 1, 5, 589.00, 19),
    (12, "KI-40112", "Rillenkugellager 6205-2RS", 60, "Stk", 8.45, 1, None, 507.00, 19),
    (13, "KI-20844", "Sechskantmutter DIN 934 M10 8 verz.", 1000, "Stk", 3.85, 100, None, 38.50, 19),
    (14, "BU-90011", "Fachbuch: Tabellenbuch Metall, 48. Aufl.", 2, "Stk", 34.90, 1, None, 69.80, 7),
    (15, "DL-00001", "Versandkostenpauschale", 1, "psch", 18.50, 1, None, 18.50, 19),
]
ITEM_FIELDS = ("position", "article_number", "description", "quantity", "unit", "unit_price",
               "price_unit", "discount_percent", "line_total", "vat_rate")

EXPECTED = {
    "document_type": "invoice",
    "document_number": "RE-2026-10457",
    "document_date": "2026-10-14",
    "service_date": "2026-10-13",
    "due_date": "2026-11-13",
    "currency": "EUR",
    "supplier": {"name": "Kessler Industrietechnik GmbH", "vat_id": "DE287364519"},
    "buyer": {
        "name": "Rheinwerk Anlagenbau AG",
        "street": "Hafenstraße 88",
        "postal_code": "47119",
        "city": "Duisburg",
        "customer_number": "40217",
    },
    "order_reference": "4500093560",
    "delivery_note_number": "LS-59012",
    "referenced_invoice": None,
    "line_items": [dict(zip(ITEM_FIELDS, item)) for item in ITEMS],
    "totals": {
        # Printed 5.213,22; the 19% lines sum to 5.249,22. Extracted as printed.
        "net_by_vat_rate": {"19": 5213.22, "7": 69.80},
        "vat_by_vat_rate": {"19": 990.51, "7": 4.89},
        "net_total": 5283.02,
        "vat_total": 995.40,
        "gross_total": 6278.42,
    },
    # "innerhalb von 7 Tagen ab Rechnungsdatum": 14.10.2026 + 7 days.
    "cash_discount": {"percent": 3.0, "until": "2026-10-21", "amount": 188.35},
}

# Printed "Übertrag" at the bottom of page 1: last position on the page -> amount.
# Used only to check the extracted line totals, never as an output value.
PRINTED_CARRY_OVERS = {10: Decimal("4096.22")}


def extract_inv04():
    # Round-trip through JSON so we test exactly what extract.py writes.
    return json.loads(json.dumps(extract(PDF)))


def test_inv04_matches_values_from_pdf():
    result = extract_inv04()
    assert len(result["line_items"]) == 15
    assert result == EXPECTED


def test_inv04_validates_against_schema():
    schema = json.loads((PACK / "output_schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(extract_inv04())


def test_inv04_printed_errors_are_not_corrected():
    result = extract_inv04()
    line7 = next(i for i in result["line_items"] if i["position"] == 7)
    assert line7["line_total"] == 1284.52
    assert result["totals"]["net_by_vat_rate"]["19"] == 5213.22


def test_inv04_running_line_totals_match_printed_carry_overs():
    items = extract_inv04()["line_items"]
    for last_position, printed in PRINTED_CARRY_OVERS.items():
        running = sum(Decimal(str(i["line_total"])) for i in items if i["position"] <= last_position)
        assert running == printed, f"through pos {last_position}: {running} != printed {printed}"


def test_inv04_liefertermin_is_not_used():
    # Page 1 header prints "Liefertermin KW 42/2026"; it is not a date field in the schema.
    text = json.dumps(extract_inv04(), ensure_ascii=False)
    assert "KW" not in text and "42/2026" not in text


# --- Skonto wording, with hand-made rows ------------------------------------

def make_row(text):
    words, x = [], 51
    for t in text.split():
        words.append({"text": t, "x0": x, "x1": x + 10, "top": 100})
        x += 15
    return [words]


def test_skonto_with_date_still_works():
    rows = make_row("Bei Zahlung bis 16.10.2026 abzüglich 2 % Skonto (= 19,08 EUR).")
    assert read_cash_discount(rows, "2026-10-06") == {"percent": 2.0, "until": "2026-10-16", "amount": 19.08}


def test_skonto_days_cross_month_end():
    rows = make_row("Bei Zahlung innerhalb von 21 Tagen ab Rechnungsdatum 3 % Skonto (= 1,00 EUR).")
    assert read_cash_discount(rows, "2026-10-14")["until"] == "2026-11-04"


def test_skonto_not_understood_raises():
    rows = make_row("Bei Zahlung sofort 3 % Skonto (= 1,00 EUR).")
    with pytest.raises(ValueError, match="Skonto row not understood"):
        read_cash_discount(rows, "2026-10-14")
