# Kessler Invoice Fingerprint

> Template: replace every TODO with what you actually built, then delete this line.

Extracts structured JSON from Kessler Industrietechnik GmbH PDFs and validates the printed numbers.

## Setup

Requires Python TODO (version you tested).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

TODO: list any system dependency, such as Tesseract if you attempted the bonus.

## How to run

```bash
python extract.py pack/INV-01_RE-2026-10418.pdf
python validate.py outputs/
python -m pytest tests/ -q
```

TODO: add the command to process all documents, if you have one.

## Design overview

TODO: in your own words, explain:
- how a PDF moves through the code
- how the layout is detected
- what is generic and what is supplier-specific
- how line items and note lines are identified

## Validation results

TODO: summarise what the report found. Full report: `outputs/validation_report.md`.

## Decisions and assumptions

TODO: list each decision and why you made it. Include:
- values derived rather than printed
- how credit note signs are handled
- what V7 counts as an "amount"

## Known limitations

TODO: be specific about what would break the extractor.

## Bonus: INV-06

TODO: delete this section if you did not attempt it.

| Field | Trust? | Why |
|---|---|---|
| TODO | TODO | TODO |
