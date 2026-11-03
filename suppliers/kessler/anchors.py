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
