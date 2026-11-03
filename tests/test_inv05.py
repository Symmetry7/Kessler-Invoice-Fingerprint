import json
from pathlib import Path

import pdfplumber
import pytest
from jsonschema import Draft202012Validator, FormatChecker

from suppliers.kessler import extract, layout_2026, layout_classic
from suppliers.kessler.detect import detect_layout

PACK = Path(__file__).resolve().parent.parent / "pack"
PDF = PACK / "INV-05_2026-R-00117.pdf"

# Values transcribed by hand from the PDF words (pdfplumber dump), not from extractor output.
# (position, article_number, description incl. notes, quantity, unit, unit_price, price_unit, discount_percent, line_total, vat_rate)
ITEMS = [
    (1, "KI-40112", "Rillenkugellager 6205-2RS", 30, "Stk", 8.69, 1, None, 260.70, 19),
    # Printed 465,60 with a discount row "abzgl. Sonderrabatt 3 % auf 465,60 € -13,97 €": 465,60 - 13,97.
    (2, "KI-31009", "Linearführungswagen HGH25CA", 4, "Stk", 116.40, 1, 3, 451.63, 19),
    (3, "KI-20811", "Sechskantschraube DIN 933 M10x40 8.8 verz. Preis je Stück (neue Preisliste 2026/2)",
     600, "Stk", 0.152, 1, None, 91.20, 19),
    (4, "KI-77002", "Schmierfett Lithium EP2 400g Kartusche", 12, "Stk", 10.15, 1, None, 121.80, 19),
    (5, "BU-90034", "Fachbuch: Hydraulik in Theorie und Praxis", 1, "Stk", 49.80, 1, None, 49.80, 7),
]
ITEM_FIELDS = ("position", "article_number", "description", "quantity", "unit", "unit_price",
               "price_unit", "discount_percent", "line_total", "vat_rate")

EXPECTED = {
    "document_type": "invoice",
    "document_number": "2026-R-00117",
    "document_date": "2026-10-19",
    "service_date": "2026-10-16",
    "due_date": "2026-11-18",
    "currency": "EUR",
    "supplier": {"name": "Kessler Industrietechnik GmbH", "vat_id": "DE287364519"},
    "buyer": {
        "name": "Rheinwerk Anlagenbau AG",
        "street": "Hafenstraße 88",
        "postal_code": "47119",
        "city": "Duisburg",
        "customer_number": "40217",
    },
    "order_reference": "4500093701",
    "delivery_note_number": "LS-59188",
    "referenced_invoice": None,
    "line_items": [dict(zip(ITEM_FIELDS, item)) for item in ITEMS],
    "totals": {
        # Only "Summe netto" is printed: per-rate net is derived from the line totals.
        "net_by_vat_rate": {"19": 925.33, "7": 49.80},
        "vat_by_vat_rate": {"19": 175.81, "7": 3.49},
        "net_total": 975.13,
        "vat_total": 179.30,
        "gross_total": 1154.43,
    },
    # "Kein Skontoabzug."
    "cash_discount": None,
}


def extract_inv05():
    # Round-trip through JSON so we test exactly what extract.py writes.
    return json.loads(json.dumps(extract(PDF)))


def test_inv05_matches_values_from_pdf():
    result = extract_inv05()
    assert len(result["line_items"]) == 5
    assert result == EXPECTED


def test_inv05_validates_against_schema():
    schema = json.loads((PACK / "output_schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(extract_inv05())


def test_inv05_excluded_text_is_not_in_output():
    text = json.dumps(extract_inv05(), ensure_ascii=False)
    # Attention line and country in the address window; notice date "Ab 01.10.2026".
    for unwanted in ("z. Hd.", "Kreditorenbuchhaltung", "DEUTSCHLAND", "2026-10-01", "01.10.2026",
                     "abzgl.", "Sonderrabatt"):
        assert unwanted not in text, unwanted


def test_detection_picks_layout_per_document():
    for pdf_path in sorted(PACK.glob("INV-0[1-5]_*.pdf")):
        with pdfplumber.open(pdf_path) as pdf:
            expected = layout_2026 if pdf_path.name.startswith("INV-05") else layout_classic
            assert detect_layout(pdf) is expected, pdf_path.name


# --- table rows and title, with hand-made rows ------------------------------

# make_rows gives every word a width of 5, so right-aligned amounts are placed where their
# centre falls in the PDF (inside the Betrag column, which starts at 542).
HEADER = [("Pos", 51), ("Menge", 77), ("Einh.", 108), ("Artikel", 142), ("Beschreibung", 210),
          ("Preis/Einh.", 426), ("MwSt", 478), ("Betrag", 542)]
ITEM_ROW = [("002", 51), ("4", 97), ("Stk", 108), ("KI-31009", 142), ("Wagen", 210),
            ("116,40", 435), ("€", 463), ("19%", 482), ("465,60", 545), ("€", 562)]
DISCOUNT_ROW = [("abzgl.", 210), ("Sonderrabatt", 233), ("3", 282), ("%", 288), ("auf", 298),
                ("465,60", 311), ("€", 338), ("-13,97", 545), ("€", 562)]
END_ROW = [("Summe", 340), ("netto", 374), ("975,13", 532), ("€", 562)]


def make_rows(*rows):
    return [[{"text": t, "x0": x, "x1": x + 5, "top": 100 + 10 * n} for t, x in row]
            for n, row in enumerate(rows)]


def test_discount_row_is_applied_to_item_above():
    items = layout_2026.read_line_items(make_rows(HEADER, ITEM_ROW, DISCOUNT_ROW, END_ROW))
    assert len(items) == 1
    assert items[0]["discount_percent"] == 3.0
    assert items[0]["line_total"] == 451.63


def test_discount_row_without_item_raises():
    with pytest.raises(ValueError, match="discount row with no item"):
        layout_2026.read_line_items(make_rows(HEADER, DISCOUNT_ROW, END_ROW))


def test_second_discount_row_on_same_item_raises():
    with pytest.raises(ValueError, match="second discount row"):
        layout_2026.read_line_items(make_rows(HEADER, ITEM_ROW, DISCOUNT_ROW, DISCOUNT_ROW, END_ROW))


def test_missing_title_raises():
    with pytest.raises(ValueError, match="title"):
        layout_2026.read_document_type(make_rows([("Gutschrift", 51)]))
