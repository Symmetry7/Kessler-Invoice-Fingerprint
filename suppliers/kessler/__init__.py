"""Kessler Industrietechnik GmbH documents."""
import pdfplumber


def extract(pdf_path):
    """Return the extracted document as a dict matching output_schema.json."""
    from suppliers.kessler.detect import detect_layout

    with pdfplumber.open(pdf_path) as pdf:
        return detect_layout(pdf).parse(pdf)
