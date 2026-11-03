"""Pick the parser for a Kessler document."""
from core.pdf_words import page_rows, row_text
from suppliers.kessler import anchors, layout_2026, layout_classic


def detect_layout(pdf):
    """Return the layout parser module for this PDF."""
    first_page_text = " ".join(row_text(r) for r in page_rows(pdf.pages[0]))
    if any(label in first_page_text for label in anchors.DOCUMENT_NUMBER.values()):
        return layout_classic
    if anchors.LAYOUT_2026_NUMBER in first_page_text:
        return layout_2026
    raise ValueError("unknown Kessler layout")
