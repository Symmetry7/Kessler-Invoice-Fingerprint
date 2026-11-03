import json
from decimal import Decimal
from pathlib import Path

import pdfplumber
import pytest
from jsonschema import Draft202012Validator, FormatChecker

from core.pdf_words import page_rows
from suppliers.kessler import anchors, extract
from suppliers.kessler.layout_classic import find_label, read_line_items, value_after

PACK = Path(__file__).resolve().parent.parent / "pack"
PDF = PACK / "INV-02_RE-2026-10431.pdf"

# Values transcribed by hand from the PDF words (pdfplumber dump), not from extractor output.
# (position, article_number, description incl. notes, quantity, unit, unit_price, price_unit, discount_percent, line_total, vat_rate)
ITEMS = [
    (10, "KI-40112", "Rillenkugellager 6205-2RS Charge 2026-114, Zeichnung 7713-B", 12, "Stk", 8.45, 1, None, 101.40, 19),
    (20, "KI-40118", "Rillenkugellager 6206-2Z", 1, "Stk", 10.90, 1, 10, 9.81, 19),
    (30, "KI-20811", "Sechskantschraube DIN 933 M10x40 8.8 verz.", 1000, "Stk", 14.60, 100, None, 146.00, 19),
    (40, "KI-20844", "Sechskantmutter DIN 934 M10 8 verz. Zuschnitt auf Maß, Toleranz ±0,5 mm", 500, "Stk", 3.85, 100, None, 19.25, 19),
    (50, "KI-20902", "Scheibe DIN 125 A 10,5 St verz.", 200, "Stk", 1.95, 100, 10, 3.51, 19),
    (60, "KI-71004", "Zahnriemen HTD 8M-1200-30", 12, "Stk", 46.80, 1, 5, 533.52, 19),
    (70, "KI-63310", 'Hydraulikschlauch 2SN DN10 1/2" Ersatz für Pos. 12 aus Auftrag 4500091180', 12.5, "m", 12.40, 1, 5, 147.25, 19),
    (80, "KI-63377", "Pressfitting DKOL M18x1,5 12L", 6, "Stk", 6.75, 1, None, 40.50, 19),
    (90, "BU-90011", "Fachbuch: Tabellenbuch Metall, 48. Aufl.", 2, "Stk", 34.90, 1, None, 69.80, 7),
    (100, "KI-55219", "Spannelement Typ RFN 7012 40x65 lt. Ihrer Anfrage vom 11.09.2026 Liefertermin bestätigt: KW 41/2026", 1, "Stk", 38.15, 1, None, 38.15, 19),
    (110, "KI-31009", "Linearführungswagen HGH25CA", 2, "Stk", 112.90, 1, 5, 214.51, 19),
    (120, "KI-31044", "Profilschiene HGR25 L=1500 mm", 10, "Stk", 96.30, 1, None, 963.00, 19),
    (130, "KI-77002", "Schmierfett Lithium EP2 400g Kartusche Charge 2026-114, Zeichnung 7713-B", 10, "Stk", 9.85, 1, None, 98.50, 19),
    (140, "KI-40112", "Rillenkugellager 6205-2RS", 12, "Stk", 8.45, 1, 10, 91.26, 19),
    (150, "KI-40118", "Rillenkugellager 6206-2Z", 12, "Stk", 10.90, 1, 5, 124.26, 19),
    (160, "KI-20811", "Sechskantschraube DIN 933 M10x40 8.8 verz. Zuschnitt auf Maß, Toleranz ±0,5 mm", 1500, "Stk", 14.60, 100, None, 219.00, 19),
    (170, "KI-20844", "Sechskantmutter DIN 934 M10 8 verz.", 1500, "Stk", 3.85, 100, 5, 54.86, 19),
    (180, "KI-20902", "Scheibe DIN 125 A 10,5 St verz.", 1000, "Stk", 1.95, 100, None, 19.50, 19),
    (190, "KI-71004", "Zahnriemen HTD 8M-1200-30 Ersatz für Pos. 12 aus Auftrag 4500091180", 20, "Stk", 46.80, 1, None, 936.00, 19),
    (200, "BU-90034", "Fachbuch: Hydraulik in Theorie und Praxis", 5, "Stk", 49.80, 1, None, 249.00, 7),
    (210, "KI-63377", "Pressfitting DKOL M18x1,5 12L", 6, "Stk", 6.75, 1, None, 40.50, 19),
    (220, "KI-88120", "Kabelkanal 60x60 grau lt. Ihrer Anfrage vom 11.09.2026 Liefertermin bestätigt: KW 41/2026", 25, "m", 7.20, 1, None, 180.00, 19),
    (230, "KI-55219", "Spannelement Typ RFN 7012 40x65", 2, "Stk", 38.15, 1, None, 76.30, 19),
    (240, "KI-31009", "Linearführungswagen HGH25CA", 1, "Stk", 112.90, 1, None, 112.90, 19),
    (250, "KI-31044", "Profilschiene HGR25 L=1500 mm Charge 2026-114, Zeichnung 7713-B", 6, "Stk", 96.30, 1, None, 577.80, 19),
    (260, "KI-77002", "Schmierfett Lithium EP2 400g Kartusche", 4, "Stk", 9.85, 1, None, 39.40, 19),
]
ITEM_FIELDS = ("position", "article_number", "description", "quantity", "unit", "unit_price",
               "price_unit", "discount_percent", "line_total", "vat_rate")

EXPECTED = {
    "document_type": "invoice",
    "document_number": "RE-2026-10431",
    "document_date": "2026-10-09",
    "service_date": "2026-10-07",
    "due_date": "2026-11-08",
    "currency": "EUR",
    "supplier": {"name": "Kessler Industrietechnik GmbH", "vat_id": "DE287364519"},
    "buyer": {
        "name": "Rheinwerk Anlagenbau AG",
        "street": "Hafenstraße 88",
        "postal_code": "47119",
        "city": "Duisburg",
        "customer_number": "40217",
    },
    "order_reference": "4500093402",
    "delivery_note_number": "LS-58907",
    "referenced_invoice": None,
    "line_items": [dict(zip(ITEM_FIELDS, item)) for item in ITEMS],
    "totals": {
        "net_by_vat_rate": {"19": 4787.18, "7": 318.80},
        "vat_by_vat_rate": {"19": 909.56, "7": 22.32},
        "net_total": 5105.98,
        "vat_total": 931.88,
        "gross_total": 6037.86,
    },
    "cash_discount": {"percent": 2.0, "until": "2026-10-19", "amount": 120.76},
}

# Printed "Übertrag" at the bottom of pages 1 and 2: last position on the page -> amount.
# Used only to check the extracted line totals, never as an output value.
PRINTED_CARRY_OVERS = {110: Decimal("1323.70"), 220: Decimal("4299.58")}


def extract_inv02():
    # Round-trip through JSON so we test exactly what extract.py writes.
    return json.loads(json.dumps(extract(PDF)))


def test_inv02_matches_values_from_pdf():
    result = extract_inv02()
    assert len(result["line_items"]) == 26
    assert result == EXPECTED


def test_inv02_validates_against_schema():
    schema = json.loads((PACK / "output_schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(extract_inv02())


def test_inv02_running_line_totals_match_printed_carry_overs():
    items = extract_inv02()["line_items"]
    for last_position, printed in PRINTED_CARRY_OVERS.items():
        running = sum(Decimal(str(i["line_total"])) for i in items if i["position"] <= last_position)
        assert running == printed, f"through pos {last_position}: {running} != printed {printed}"


def test_inv02_repeated_labels_cannot_overwrite_values():
    """Pages 2 and 3 repeat the Rechnungs-Nr./Datum header and every page repeats the footer.
    The parser reads header fields from page 1 only. Labels searched on all pages are either
    printed once (totals, payment, on page 3) or repeat with the same value (footer VAT ID)."""
    with pdfplumber.open(PDF) as pdf:
        pages = [page_rows(page) for page in pdf.pages]

    def pages_with(label):
        return [n for n, rows in enumerate(pages, 1) if find_label(rows, label)[0]]

    assert pages_with(anchors.DOCUMENT_NUMBER["invoice"]) == [1, 2, 3]
    assert pages_with(anchors.DOCUMENT_DATE) == [1, 2, 3]
    for label in (anchors.NET, anchors.VAT, anchors.GROSS["invoice"], anchors.DUE, anchors.SKONTO):
        assert pages_with(label) == [3], label
    assert [value_after(rows, anchors.VAT_ID)[0] for rows in pages] == ["DE287364519"] * 3


# --- table edges, with hand-made rows ---------------------------------------

HEADER = [("Pos.", 51), ("Art.-Nr.", 85), ("Bezeichnung", 158.7), ("Menge", 337.5), ("ME", 371.3),
          ("Einzelpreis", 404.6), ("PE", 459.9), ("Rab.", 477.9), ("Gesamt", 516.7), ("USt", 563.7)]


def make_row(top, *words):
    """words: (text, x0) pairs; each word is 10pt wide."""
    return [{"text": t, "x0": x0, "x1": x0 + 10, "top": top} for t, x0 in words]


def test_note_at_top_of_page_raises():
    rows = [make_row(100, *HEADER), make_row(120, ("Charge", 158.7), ("2026-114", 185))]
    with pytest.raises(ValueError, match="note line with no item above it"):
        read_line_items(rows)


def test_carry_over_from_previous_page_is_only_accepted_right_after_the_header():
    item = make_row(140, ("10", 51), ("KI-1", 85), ("Teil", 158.7), ("1", 353), ("Stk", 371.3),
                    ("1,00", 437), ("1", 465.8), ("1,00", 531.5), ("19", 577.3))
    carry_in = make_row(160, ("Übertrag", 158.7), ("von", 196.5), ("Seite", 214), ("1", 236.7), ("1,00", 531.5))
    end = make_row(180, ("Übertrag", 158.7), ("1,00", 531.5))
    with pytest.raises(ValueError, match="unexpected row"):
        read_line_items([make_row(100, *HEADER), item, carry_in, end])


def test_table_without_end_row_raises():
    rows = [make_row(100, *HEADER),
            make_row(120, ("10", 51), ("KI-1", 85), ("Teil", 158.7), ("1", 353), ("Stk", 371.3),
                     ("1,00", 437), ("1", 465.8), ("1,00", 531.5), ("19", 577.3))]
    with pytest.raises(ValueError, match="table end not found"):
        read_line_items(rows)
