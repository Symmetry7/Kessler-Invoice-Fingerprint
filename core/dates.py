"""German date strings -> ISO dates."""
from datetime import datetime


def parse_de_date(text):
    """'06.10.2026' -> '2026-10-06'. Raises ValueError for an invalid date."""
    return datetime.strptime(text.strip(), "%d.%m.%Y").date().isoformat()
