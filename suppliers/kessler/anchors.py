"""Labels exactly as printed on Kessler documents.
Labels that differ between invoices and credit notes are dicts keyed by document_type."""

# Header block
DOCUMENT_NUMBER = {"invoice": "Rechnungs-Nr.", "credit_note": "Gutschrift-Nr."}
REFERENCED_INVOICE = "Bezug Rechnung"
DOCUMENT_DATE = "Datum"
CUSTOMER_NUMBER = "Kunden-Nr."
ORDER_REFERENCE = "Ihre Bestellung"
DELIVERY_NOTE = "Lieferschein-Nr."
SERVICE_DATE = "Leistungsdatum"

# Address window: the return-address line separates its parts with this
SENDER_SEPARATOR = "·"

# Title
TITLE = {"invoice": "RECHNUNG", "credit_note": "GUTSCHRIFT"}

# Line-item table
TABLE_HEADER = "Pos."
CARRY_OVER = "Übertrag"  # last row on a page that continues on the next one
CARRY_OVER_FROM = "Übertrag von Seite"  # first row under the header on the next page

# Totals
NET = "Nettobetrag"
VAT = "zzgl."
GROSS = {"invoice": "Rechnungsbetrag", "credit_note": "Gutschriftsbetrag"}
CURRENCY = "EUR"

# Payment terms
DUE = "Zahlbar bis"
SKONTO = "Skonto"

# Footer
VAT_ID = "USt-IdNr."


# --- 2026 layout (labels on the left, address window on the right) ---------
LAYOUT_2026_NUMBER = "Rechnung Nr."  # also used by detect.py
LAYOUT_2026_TITLE = "Rechnung"  # a row with only this word
LAYOUT_2026_DATE = "Rechnungsdatum"
LAYOUT_2026_SERVICE_DATE = "Lieferdatum"
LAYOUT_2026_CUSTOMER_NUMBER = "Kundennummer"
LAYOUT_2026_ORDER_REFERENCE = "Bestellnummer"
LAYOUT_2026_DELIVERY_NOTE = "Lieferschein"
LAYOUT_2026_TABLE_HEADER = "Pos"
LAYOUT_2026_DISCOUNT = "abzgl."  # first word of a discount row under an item
LAYOUT_2026_NET = "Summe netto"  # one net total for all rates, ends the table
LAYOUT_2026_VAT = "MwSt"
LAYOUT_2026_GROSS = "Gesamtbetrag"
LAYOUT_2026_CURRENCY_SYMBOL = "€"
LAYOUT_2026_TERMS = "Zahlungsziel:"
LAYOUT_2026_NO_SKONTO = "Kein Skontoabzug."
