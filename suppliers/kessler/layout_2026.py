"""2026 Kessler layout: labelled header block on the left, address window on the right,
one "Summe netto" for all VAT rates, discounts as separate rows under their item."""
import re

from core.dates import parse_de_long_date
from core.numbers import parse_de_number
from core.pdf_words import find_label, page_rows, row_text, split_into_columns, value_after
from suppliers.kessler import anchors
from suppliers.kessler.columns import HEADER_FIELDS_2026


def parse(pdf):
    pages = [page_rows(page) for page in pdf.pages]
    first = pages[0]
    all_rows = [row for rows in pages for row in rows]

    doc_type = read_document_type(first)
    supplier_name, buyer_lines = read_address_window(first)
    postal_index = next(i for i, line in enumerate(buyer_lines) if re.match(r"\d{5} ", line))
    postal_code, city = buyer_lines[postal_index].split(" ", 1)

    line_items = [item for rows in pages for item in read_line_items(rows)]
    vat_by_rate = read_vat_by_rate(all_rows)
    gross_row, _ = find_label(all_rows, anchors.LAYOUT_2026_GROSS)
    if gross_row is None:
        raise ValueError(f"label not found: {anchors.LAYOUT_2026_GROSS}")

    return {
        "document_type": doc_type,
        "document_number": value_after(first, anchors.LAYOUT_2026_NUMBER)[0],
        "document_date": read_long_date(first, anchors.LAYOUT_2026_DATE),
        "service_date": read_long_date(first, anchors.LAYOUT_2026_SERVICE_DATE),
        "due_date": read_due_date(all_rows),
        "currency": "EUR",
        "supplier": {
            "name": supplier_name,
            "vat_id": value_after(all_rows, anchors.VAT_ID)[0].replace(" ", ""),
        },
        "buyer": {
            # Lines between the name and the street (z. Hd. ...) and after the city (country) are skipped.
            "name": buyer_lines[0],
            "street": buyer_lines[postal_index - 1],
            "postal_code": postal_code,
            "city": city,
            "customer_number": value_after(first, anchors.LAYOUT_2026_CUSTOMER_NUMBER)[0],
        },
        "order_reference": value_after(first, anchors.LAYOUT_2026_ORDER_REFERENCE)[0],
        "delivery_note_number": value_after(first, anchors.LAYOUT_2026_DELIVERY_NOTE)[0],
        "referenced_invoice": None,
        "line_items": line_items,
        "totals": {
            # Not printed per rate (only "Summe netto"): derived from the line totals.
            "net_by_vat_rate": net_by_rate_from_lines(line_items),
            "vat_by_vat_rate": vat_by_rate,
            "net_total": euro_amount(find_label(all_rows, anchors.LAYOUT_2026_NET)[0]),
            "vat_total": round(sum(vat_by_rate.values()), 2),
            # euro_amount raises if the row has no "€": that is the currency check.
            "gross_total": euro_amount(gross_row),
        },
        "cash_discount": read_cash_discount(all_rows),
    }


# --- header area ----------------------------------------------------------

def read_document_type(rows):
    """Only invoices are known in this layout: a row with just the title "Rechnung" must be printed."""
    if not any(row_text(row) == anchors.LAYOUT_2026_TITLE for row in rows):
        raise ValueError(f"document title {anchors.LAYOUT_2026_TITLE!r} not found")
    return "invoice"


def read_long_date(rows, label):
    """The label's value is a date like '19. Oktober 2026' (the first three words after the label)."""
    return parse_de_long_date(" ".join(value_after(rows, label)[:3]))


def read_address_window(rows):
    """Return (supplier name, buyer lines) from the address window on the right.
    The window starts at the return-address line (the last row with '·' above the title)
    and ends at the title. Its left edge is the first word of the buyer's first line."""
    title_index = next(i for i, row in enumerate(rows) if row_text(row) == anchors.LAYOUT_2026_TITLE)
    sender_index = max(i for i, row in enumerate(rows[:title_index])
                       if anchors.SENDER_SEPARATOR in [w["text"] for w in row])
    window_x = rows[sender_index + 1][0]["x0"]

    lines = []
    for row in rows[sender_index:title_index]:
        right = [w for w in row if w["x0"] >= window_x]
        if right:
            lines.append(row_text(right))
    supplier_name = lines[0].split(anchors.SENDER_SEPARATOR)[0].strip()
    return supplier_name, lines[1:]


# --- line items -----------------------------------------------------------

DISCOUNT_PERCENT = re.compile(r"([\d,]+) % auf")


def read_line_items(rows):
    """Line items on one page, using the column positions from this page's header row."""
    header, _ = find_label(rows, anchors.LAYOUT_2026_TABLE_HEADER)
    if header is None:
        return []
    columns = [(w["x0"], HEADER_FIELDS_2026[w["text"]]) for w in header if w["text"] in HEADER_FIELDS_2026]

    items = []
    for row in rows[rows.index(header) + 1:]:
        if row_text(row).startswith(anchors.LAYOUT_2026_NET):
            return items
        cells = split_into_columns(row, columns)
        if cells.get("position", "").isdigit():
            items.append(make_item(cells))
        elif row[0]["text"] == anchors.LAYOUT_2026_DISCOUNT:
            apply_discount(items, cells, row)
        elif list(cells) == ["description"]:
            # Note line under an item: belongs to that item's description.
            if not items:
                raise ValueError(f"note line with no item above it on this page: {row_text(row)}")
            items[-1]["description"] += " " + cells["description"]
        else:
            raise ValueError(f"unexpected row in line-item table: {row_text(row)}")
    # shortcut: assumes the table ends on the page it starts on (INV-05 is one page), add carry-over handling for multi-page 2026 documents
    raise ValueError(f"table end not found ({anchors.LAYOUT_2026_NET})")


def apply_discount(items, cells, row):
    """'abzgl. Sonderrabatt 3 % auf 465,60 € ... -13,97 €': set the item's discount and
    subtract the printed discount amount from its printed line total."""
    if not items:
        raise ValueError(f"discount row with no item above it: {row_text(row)}")
    item = items[-1]
    if item["discount_percent"] is not None:
        raise ValueError(f"second discount row on position {item['position']}: {row_text(row)}")
    match = DISCOUNT_PERCENT.search(cells["description"])
    if match is None or "line_total" not in cells:
        raise ValueError(f"discount row not understood: {row_text(row)}")
    amount = parse_de_number(cells["line_total"].split()[0])
    if amount >= 0:
        raise ValueError(f"discount amount is not negative: {row_text(row)}")
    item["discount_percent"] = parse_de_number(match.group(1))
    item["line_total"] = round(item["line_total"] + amount, 2)


def make_item(cells):
    # Price and amount cells end with a separate "€" word; the VAT cell is like "19%".
    return {
        "position": int(cells["position"]),
        "article_number": cells["article_number"],
        "description": cells["description"],
        "quantity": parse_de_number(cells["quantity"]),
        "unit": cells["unit"],
        "unit_price": parse_de_number(cells["unit_price"].split()[0]),
        "price_unit": 1.0,  # no PE column in this layout
        "discount_percent": None,  # set by a discount row under the item
        "line_total": parse_de_number(cells["line_total"].split()[0]),
        "vat_rate": int(cells["vat_rate"].rstrip("%")),
    }


# --- totals and payment terms ---------------------------------------------

def euro_amount(row):
    """Amount printed before the final '€' of a totals row. Raises if the '€' is missing."""
    texts = [w["text"] for w in row]
    if texts[-1] != anchors.LAYOUT_2026_CURRENCY_SYMBOL:
        raise ValueError(f"currency symbol not found: {row_text(row)}")
    return parse_de_number(texts[-2])


def read_vat_by_rate(rows):
    """{rate: amount} from rows like 'MwSt 19% 175,81 €'."""
    vat = {}
    for row in rows:
        texts = [w["text"] for w in row]
        if texts[0] == anchors.LAYOUT_2026_VAT and texts[1].endswith("%"):
            vat[texts[1].rstrip("%")] = euro_amount(row)
    return vat


def net_by_rate_from_lines(line_items):
    net = {}
    for item in line_items:
        rate = str(item["vat_rate"])
        net[rate] = round(net.get(rate, 0) + item["line_total"], 2)
    return net


DUE_DATE = re.compile(r"\(bis (\d{1,2}\. \S+ \d{4})\)")


def read_due_date(rows):
    """Printed date in 'Zahlungsziel: 30 Tage netto (bis 18. November 2026).'"""
    row, _ = find_label(rows, anchors.LAYOUT_2026_TERMS)
    if row is None:
        return None
    match = DUE_DATE.search(row_text(row))
    if match is None:
        raise ValueError(f"payment terms not understood: {row_text(row)}")
    return parse_de_long_date(match.group(1))


def read_cash_discount(rows):
    """'Kein Skontoabzug.' means no cash discount. Any other Skonto wording is not supported yet."""
    text = " ".join(row_text(row) for row in rows)
    if "Skonto" in text.replace(anchors.LAYOUT_2026_NO_SKONTO, ""):
        raise ValueError("Skonto terms in the 2026 layout are not supported")
    return None
