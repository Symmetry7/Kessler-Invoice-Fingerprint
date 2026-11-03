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
