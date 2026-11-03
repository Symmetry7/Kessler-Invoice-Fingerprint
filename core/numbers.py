"""German number strings -> float."""


def parse_de_number(text):
    """'1.234,56' -> 1234.56. A trailing minus ('225,80-') means negative."""
    text = text.strip()
    sign = 1
    if text.endswith("-"):
        sign = -1
        text = text[:-1]
    return sign * float(text.replace(".", "").replace(",", "."))
