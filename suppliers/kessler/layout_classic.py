"""Classic Kessler layout: labelled header block on the right, address window on the left,
one table row per item, per-rate totals below the table."""
import re
from datetime import date, timedelta

from core.dates import parse_de_date
from core.numbers import parse_de_number
from core.pdf_words import page_rows, row_text
from suppliers.kessler import anchors
from suppliers.kessler.columns import HEADER_FIELDS


def parse(pdf):
    pages = [page_rows(page) for page in pdf.pages]
    first = pages[0]
    all_rows = [row for rows in pages for row in rows]

    doc_type = read_document_type(first)
    supplier_name, buyer_lines = read_address_window(first, doc_type)
    postal_index = next(i for i, line in enumerate(buyer_lines) if re.match(r"\d{5} ", line))
    postal_code, city = buyer_lines[postal_index].split(" ", 1)

    document_date = parse_de_date(value_after(first, anchors.DOCUMENT_DATE)[0])
    net_by_rate, vat_by_rate = read_totals_by_rate(all_rows)
    gross_label = anchors.GROSS[doc_type]
    gross_words = value_after(all_rows, gross_label)
    # shortcut: currency is checked on the gross row as printed on INV-01 and INV-03, recheck for other documents
    if anchors.CURRENCY not in gross_words:
        raise ValueError(f"currency not found on the {gross_label} row: {gross_words}")

    return {
        "document_type": doc_type,
        "document_number": value_after(first, anchors.DOCUMENT_NUMBER[doc_type])[0],
        "document_date": document_date,
        "service_date": optional_date(first, anchors.SERVICE_DATE),
        "due_date": optional_date(all_rows, anchors.DUE),
        "currency": anchors.CURRENCY,
        "supplier": {
            "name": supplier_name,
            "vat_id": value_after(all_rows, anchors.VAT_ID)[0].replace(" ", ""),
        },
        "buyer": {
            "name": buyer_lines[0],
            "street": buyer_lines[postal_index - 1],
            "postal_code": postal_code,
            "city": city,
            "customer_number": value_after(first, anchors.CUSTOMER_NUMBER)[0],
        },
        "order_reference": optional_value(first, anchors.ORDER_REFERENCE),
        "delivery_note_number": optional_value(first, anchors.DELIVERY_NOTE),
        # The first word drops the printed "v. <date>" after the invoice number.
        "referenced_invoice": (optional_value(first, anchors.REFERENCED_INVOICE)
                               if doc_type == "credit_note" else None),
        "line_items": [item for rows in pages for item in read_line_items(rows)],
        "totals": {
            "net_by_vat_rate": net_by_rate,
            "vat_by_vat_rate": vat_by_rate,
            # Sum of the printed per-rate values, never of the line items.
            "net_total": round(sum(net_by_rate.values()), 2),
            "vat_total": round(sum(vat_by_rate.values()), 2),
            "gross_total": parse_de_number(gross_words[0]),
        },
        "cash_discount": read_cash_discount(all_rows, document_date),
    }


# --- label lookup ---------------------------------------------------------

def find_label(rows, label):
    """Return (row, index of the label's last word), or (None, None) if not printed."""
    parts = label.split()
    for row in rows:
        texts = [w["text"] for w in row]
        for i in range(len(texts) - len(parts) + 1):
            if texts[i:i + len(parts)] == parts:
                return row, i + len(parts) - 1
    return None, None


def value_after(rows, label):
    """Texts of the words to the right of the label on its row. Raises if the label is missing."""
    row, end = find_label(rows, label)
    if row is None:
        raise ValueError(f"label not found: {label}")
    return [w["text"] for w in row if w["x0"] > row[end]["x1"]]


def optional_value(rows, label):
    row, _ = find_label(rows, label)
    return value_after(rows, label)[0] if row else None


def optional_date(rows, label):
    value = optional_value(rows, label)
    return parse_de_date(value) if value else None


# --- header area ----------------------------------------------------------

def read_document_type(rows):
    """'invoice' or 'credit_note' from the printed title. Exactly one title must be printed."""
    found = [doc_type for doc_type, title in anchors.TITLE.items() if find_label(rows, title)[0]]
    if len(found) != 1:
        raise ValueError(f"expected exactly one document title, found: {found}")
    return found[0]


def read_address_window(rows, doc_type):
    """Return (supplier name, buyer lines) from the address window left of the label column.
    The window starts at the return-address line and ends at the document title."""
    label_row, label_index = find_label(rows, anchors.DOCUMENT_NUMBER[doc_type])
    label_x = label_row[label_index]["x0"]
    title_row, _ = find_label(rows, anchors.TITLE[doc_type])

    lines = []
    for row in rows[rows.index(label_row):rows.index(title_row)]:
        left = [w for w in row if w["x1"] < label_x]
        if left:
            lines.append(row_text(left))

    sender = next(i for i, line in enumerate(lines) if anchors.SENDER_SEPARATOR in line)
    supplier_name = lines[sender].split(anchors.SENDER_SEPARATOR)[0].strip()
    return supplier_name, lines[sender + 1:]


# --- line items -----------------------------------------------------------

def read_line_items(rows):
    """Line items on one page, using the column positions from this page's header row."""
    header, _ = find_label(rows, anchors.TABLE_HEADER)
    if header is None:
        return []
    columns = [(w["x0"], HEADER_FIELDS[w["text"]]) for w in header if w["text"] in HEADER_FIELDS]

    table = rows[rows.index(header) + 1:]
    # A carried-over sum from the previous page is only accepted directly under the header.
    if table and row_text(table[0]).startswith(anchors.CARRY_OVER_FROM):
        table = table[1:]

    items = []
    for row in table:
        texts = [w["text"] for w in row]
        if texts[0] == anchors.NET or (texts[0] == anchors.CARRY_OVER and texts[1:2] != ["von"]):
            return items
        cells = split_into_columns(row, columns)
        if cells.get("position", "").isdigit():
            items.append(make_item(cells))
        elif list(cells) == ["description"]:
            # Note line under an item (batch, reason, reference): belongs to that item's description.
            if not items:
                raise ValueError(f"note line with no item above it on this page: {row_text(row)}")
            items[-1]["description"] += " " + cells["description"]
        else:
            # shortcut: discount rows are not handled yet (none in INV-01 to INV-03)
            raise ValueError(f"unexpected row in line-item table: {row_text(row)}")
    raise ValueError(f"table end not found ({anchors.NET} or {anchors.CARRY_OVER})")


def split_into_columns(row, columns):
    """Assign each word to the column whose range contains the word's centre.
    A column runs from its header's x0 to the next header's x0."""
    cells = {}
    for word in row:
        centre = (word["x0"] + word["x1"]) / 2
        field = None
        for x0, name in columns:
            if centre >= x0:
                field = name
        if field:
            cells[field] = (cells[field] + " " + word["text"]) if field in cells else word["text"]
    return cells


def make_item(cells):
    discount = cells.get("discount_percent")
    price_unit = cells.get("price_unit")
    return {
        "position": int(cells["position"]),
        "article_number": cells["article_number"],
        "description": cells["description"],
        "quantity": parse_de_number(cells["quantity"]),
        "unit": cells["unit"],
        "unit_price": parse_de_number(cells["unit_price"]),
        "price_unit": parse_de_number(price_unit) if price_unit else 1.0,
        "discount_percent": parse_de_number(discount) if discount else None,
        "line_total": parse_de_number(cells["line_total"]),
        "vat_rate": int(cells["vat_rate"]),
    }


# --- totals and payment terms ---------------------------------------------

def read_totals_by_rate(rows):
    """{rate: amount} for net and VAT. The rate is the number before '%', the amount the last word."""
    net, vat = {}, {}
    for row in rows:
        texts = [w["text"] for w in row]
        if texts[0] in (anchors.NET, anchors.VAT) and "%" in texts:
            rate = texts[texts.index("%") - 1]
            target = net if texts[0] == anchors.NET else vat
            target[rate] = parse_de_number(texts[-1])
    return net, vat


SKONTO_UNTIL_DATE = re.compile(r"bis (\d{2}\.\d{2}\.\d{4}) .*?([\d,]+) % Skonto \(= ([\d.,]+)")
SKONTO_WITHIN_DAYS = re.compile(r"innerhalb von (\d+) Tagen ab Rechnungsdatum ([\d,]+) % Skonto \(= ([\d.,]+)")


def read_cash_discount(rows, document_date):
    """Skonto terms. The deadline is printed either as a date or as days after document_date."""
    row, _ = find_label(rows, anchors.SKONTO)
    if row is None:
        return None
    text = row_text(row)
    if match := SKONTO_UNTIL_DATE.search(text):
        until, percent, amount = match.groups()
        until = parse_de_date(until)
    elif match := SKONTO_WITHIN_DAYS.search(text):
        days, percent, amount = match.groups()
        until = (date.fromisoformat(document_date) + timedelta(days=int(days))).isoformat()
    else:
        raise ValueError(f"Skonto row not understood: {text}")
    return {
        "percent": parse_de_number(percent),
        "until": until,
        "amount": parse_de_number(amount),
    }
