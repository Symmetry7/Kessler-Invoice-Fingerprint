"""Table header labels (first word, as printed) -> schema field.
Column positions are not stored here; they are read from each page's header row."""

HEADER_FIELDS = {
    "Pos.": "position",
    "Art.-Nr.": "article_number",
    "Bezeichnung": "description",
    "Menge": "quantity",
    "ME": "unit",
    "Einzelpreis": "unit_price",
    "PE": "price_unit",
    "Rab.": "discount_percent",
    "Gesamt": "line_total",
    "USt": "vat_rate",
}

# 2026 layout: no PE and no discount column.
HEADER_FIELDS_2026 = {
    "Pos": "position",
    "Menge": "quantity",
    "Einh.": "unit",
    "Artikel": "article_number",
    "Beschreibung": "description",
    "Preis/Einh.": "unit_price",
    "MwSt": "vat_rate",
    "Betrag": "line_total",
}
