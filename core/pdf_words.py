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
