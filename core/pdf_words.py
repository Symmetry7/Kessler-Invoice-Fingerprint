"""Read PDF words with coordinates and group them into rows."""

# 1.5 (pdfplumber default is 3) splits values printed close together, e.g. "14,60" and "100".
X_TOLERANCE = 1.5
ROW_TOLERANCE = 3  # words whose tops differ by at most this many points share a row


def page_rows(page):
    """Return the page's words as rows: a list of rows, each a list of words sorted by x0."""
    words = sorted(page.extract_words(x_tolerance=X_TOLERANCE), key=lambda w: w["top"])
    rows = []
    for word in words:
        if rows and word["top"] - rows[-1][0]["top"] <= ROW_TOLERANCE:
            rows[-1].append(word)
        else:
            rows.append([word])
    return [sorted(row, key=lambda w: w["x0"]) for row in rows]


def row_text(row):
    return " ".join(w["text"] for w in row)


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


def split_into_columns(row, columns):
    """Assign each word to the column whose range contains the word's centre.
    columns is a list of (header x0, field name). A column runs from its header's x0 to the next header's x0."""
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
