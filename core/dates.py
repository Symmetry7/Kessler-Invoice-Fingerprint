"""German date strings -> ISO dates."""
from datetime import datetime


def parse_de_date(text):
    """'06.10.2026' -> '2026-10-06'. Raises ValueError for an invalid date."""
    return datetime.strptime(text.strip(), "%d.%m.%Y").date().isoformat()


GERMAN_MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
                 "September", "Oktober", "November", "Dezember"]


def parse_de_long_date(text):
    """'19. Oktober 2026' -> '2026-10-19'. Raises ValueError for an unknown month or invalid date."""
    day, month, year = text.split()
    return parse_de_date(f"{day}{GERMAN_MONTHS.index(month) + 1:02d}.{year}")
