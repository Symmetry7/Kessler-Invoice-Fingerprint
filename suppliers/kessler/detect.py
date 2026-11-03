"""Pick the parser for a Kessler document."""
from core.pdf_words import page_rows, row_text
from suppliers.kessler import anchors, layout_classic


def detect_layout(pdf):
    """Return the layout parser module for this PDF."""
    first_page_text = " ".join(row_text(r) for r in page_rows(pdf.pages[0]))
    if anchors.DOCUMENT_NUMBER in first_page_text:
        return layout_classic
    raise ValueError("unknown Kessler layout")
