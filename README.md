# Kessler Invoice Fingerprint

This project extracts structured JSON from Kessler Industrietechnik GmbH invoice and credit-note PDFs, then validates the printed numbers. It contains two parts:

- `extract.py` turns one PDF into one JSON file that follows `pack/output_schema.json`.
- `validate.py` runs checks V1 to V7, plus one extra check, X1, on the JSON files and writes a Markdown report.

## Setup

The project uses Python 3.14.0. The requirements installed successfully into a new `.venv`. A fresh-clone test was run: requirements were installed into a new `.venv`, pytest passed, INV-01 to INV-05 were extracted, and the validator reported 2 failing checks. `git status` was clean afterwards.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` pins `pdfplumber==0.11.10`, `jsonschema==4.26.0` and `pytest==9.2.0`. No system dependencies are needed, because OCR is not used.

## How to run

```bash
python extract.py pack/INV-01_RE-2026-10418.pdf   # writes outputs/INV-01_RE-2026-10418.json
python validate.py outputs/                        # writes outputs/validation_report.md
python -m pytest tests/ -q
```

There is no script that processes every document. To extract INV-01 to INV-05 in one command, use a shell loop:

```bash
for f in pack/INV-0[1-5]_*.pdf; do python extract.py "$f"; done
```

```powershell
Get-ChildItem pack\INV-0[1-5]_*.pdf | ForEach-Object { python extract.py $_.FullName }
```

On 2026-11-04, `python -m pytest tests/ -q` gave `85 passed`. At that time, extracting INV-01 to INV-05 again produced JSON identical to the committed files in `outputs/`. Running the validator on those files gave a report identical to `outputs/validation_report.md`, except for the folder name.

## Design overview

**How a PDF moves through the code**

1. `extract.py` calls `suppliers.kessler.extract(pdf_path)` and writes the result with `core.json_out.write_json` to `outputs/<pdf name without .pdf>.json`.
2. `suppliers/kessler/__init__.py` opens the PDF with pdfplumber, and `detect.detect_layout` chooses a parser module.
3. The parser's `parse(pdf)` converts each page to rows with `core.pdf_words.page_rows`. It reads words with coordinates using `x_tolerance=1.5`, and words whose `top` values differ by 3 points or less form one row. The parser then reads the header fields, address window, line items, totals and payment terms. It returns a dict that follows the schema.

**How the layout is detected:** `detect_layout` joins the text on page 1. If the text contains `Rechnungs-Nr.` or `Gutschrift-Nr.`, the classic parser (`layout_classic.py`) is used. If it contains `Rechnung Nr.`, the 2026 parser (`layout_2026.py`) is used. Any other document raises `unknown Kessler layout`.

**What is generic and what is supplier-specific**

- `core/` contains generic helpers only: `parse_de_number` (German numbers, including a trailing minus), `parse_de_date` and `parse_de_long_date`, `page_rows`, `row_text`, `find_label`, `value_after`, `split_into_columns`, and `write_json`. It contains no Kessler text.
- `suppliers/kessler/anchors.py` contains every printed label. `columns.py` maps table header labels to field names for each layout. Each layout has its own parser file, so adding a third layout means adding a new file and a new branch in `detect.py`.
- `validate.py` reads only the JSON files, uses `decimal.Decimal`, and shares no code with the extractor.

**How line items and note lines are identified:** The table header row (`Pos.` or `Pos`) is found again on every page. Each column runs from its header word's `x0` to the next header word's `x0`. `split_into_columns` assigns each word to the column that contains the word's centre, so no column positions are fixed in code. A row is handled as follows:

- **Item:** the `position` cell contains only digits.
- **Note line:** all words fall into the description column. The note is appended to the previous item's `description`, joined with single spaces.
- **Discount row (2026 layout only):** the row starts with `abzgl.`. It sets `discount_percent` on the item above and reduces that item's `line_total`.
- **Classic layout:** the table ends at `Nettobetrag` or at a page-end `Übertrag`. An `Übertrag von Seite N` row directly below the header is skipped.
- **2026 layout:** the table ends at `Summe netto`.
- **Any other row:** raises `unexpected row in line-item table`, so no row is silently dropped.

More detail for each field is in `MARKING_NOTES.md`.

## Validation results

Full report: `outputs/validation_report.md`. It covers 5 documents, and 2 checks fail, both on INV-04.

| Document | V1 | V2 | V3 | V4 | V5 | V6 | V7 | X1 |
|---|---|---|---|---|---|---|---|---|
| INV-01 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-02 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-03 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-04 | FAIL | FAIL | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-05 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

The two INV-04 failures, as reported:

- `FAIL line 7: 26.0 × 48.02 ÷ 1.0 × (1 − 0%): expected 1248.52, printed 1284.52, difference +36.00`
- `FAIL rate 19%: sum of line totals: expected 5249.22, printed 5213.22, difference -36.00`

Difference is always printed minus expected. The printed line total for line 7 probably has transposed digits. 26 × 48,02 is `1.248,52`, but the printed amount is `1.284,52`. The printed 19% net (`5.213,22`) fits the correct amount: 5249.22 − 36.00 = 5213.22. V3 and V4 also pass on the printed totals. The page 1 carry-over (`Übertrag 4.096,22`) equals the running total of positions 1 to 10 including the printed `1.284,52`, and `test_inv04_running_line_totals_match_printed_carry_overs` checks this. The carry-over therefore includes the printed line amount, but the per-rate net does not.

These FAIL results are about the document and do not indicate a parser bug. The extractor keeps the printed values.

## Decisions and assumptions

- **Printed values are never corrected.** INV-04 line 7 is extracted as printed (`line_total` `1284.52`), and the 19% net is extracted as printed (`5213.22`). `test_inv04_printed_errors_are_not_corrected` checks both values. The validator reports the inconsistency.
- **Derived values.** These values are calculated, not printed:
  - **INV-05 `net_by_vat_rate`:** the 2026 layout prints only `Summe netto 975,13 €`, so the net per rate (`{"19": 925.33, "7": 49.8}`) is the sum of the line totals for each rate. As a result, V2 on INV-05 compares the lines with their own sum and proves little. The report states this in "Note on V2". For INV-05, the useful evidence is X1's net half. The derived per-rate nets, which are the line totals, add up to the printed `Summe netto` (`net_total` `975.13`). X1's VAT half cannot fail here, because `vat_total` is calculated as the sum of the `MwSt` rows.
  - **INV-05 line 2 `line_total`:** `451.63` is the printed `465,60 €` plus the printed discount `-13,97 €` from the row `abzgl. Sonderrabatt 3 % auf 465,60 €`.
  - **INV-04 `cash_discount.until`:** the document prints `innerhalb von 7 Tagen ab Rechnungsdatum`, so the date is calculated as `document_date` + 7 days. 2026-10-14 + 7 days = `2026-10-21`.
  - **Classic `net_total` and `vat_total`:** the classic layout prints net and VAT per rate (`Nettobetrag 19 % USt …`, `zzgl. 19 % USt auf …`). `net_total` and `vat_total` are the sums of those printed per-rate values, never of the line items. In the 2026 layout, `net_total` is the printed `Summe netto`, and `vat_total` is the sum of the printed `MwSt` rows.
- **Credit-note signs.** On credit notes, `line_total` and all totals are negative. They are printed with a trailing minus (`225,80-`) and parsed by `parse_de_number`. `quantity` and `unit_price` stay positive, as printed. V1 multiplies the expected line amount by −1 for credit notes.
- **What V7 counts as an amount.** V7 checks every `line_total`, every value in `net_by_vat_rate` and `vat_by_vat_rate`, and `net_total`, `vat_total` and `gross_total`. These must be negative for credit notes and positive for invoices. A value of zero fails because it has neither sign. `cash_discount.amount` is excluded because it is an optional discount, not a document amount.
- **Not printed means `null`; printed but unparseable means an error.** For example, `service_date`, `due_date` and `cash_discount` are `null` on INV-03. An invalid printed date raises `ValueError`.
- **Buyer name.** The name is the first line of the address window. Attention and department lines (`Abt. Kreditorenbuchhaltung`, `z. Hd. Kreditorenbuchhaltung`) and the country line `DEUTSCHLAND` are never used.
- **Extra check X1.** X1 checks that the per-rate values add up to `net_total` and `vat_total`. It is reported separately from V1 to V7. It is meaningful only where the total is printed separately from the per-rate values, which means only the net half on the 2026 layout. Elsewhere the extractor calculates the total as that sum, so X1 cannot fail on current output. It would still detect a JSON file edited by hand or produced by a different extractor.

## Known limitations

- **A note line at the top of a page raises an error.** A note with no item above it on the same page raises `note line with no item above it on this page`. It is not attached to the last item on the previous page (`test_note_at_top_of_page_raises`).
- **A multi-page table in the 2026 layout is not supported.** `layout_2026.read_line_items` expects `Summe netto` on the same page as the table, and otherwise raises `table end not found`. It has no carry-over handling. INV-05 has one page.
- **Classic layout: a discount printed as a separate row is not supported.** Only the `Rab.` column is read. A separate discount row raises `unexpected row`.
- **2026 layout: no credit notes and no Skonto terms.** Only invoices with the title `Rechnung` are accepted. Any `Skonto` wording other than `Kein Skontoabzug.` raises an error. `Lieferdatum`, `Bestellnummer` and `Lieferschein` are required in this layout and do not return `null`.
- **Label and format assumptions.**
  - Values are read as the first word after a label. A VAT ID or order number printed with spaces (`DE 287 364 519`) would be truncated.
  - Buyer address lines are found from a five-digit postal code. A four-digit foreign postal code raises an error.
  - Classic per-rate totals require `%` as a separate word (`19 %`, not `19%`).
  - A right-aligned amount whose centre falls left of its column header's `x0` would be assigned to the previous column.
- **Validator tests skip when `outputs/` is empty.** `tests/test_validate.py` copies real output files from `outputs/`. If no JSON file of the needed `document_type` exists, `first_of_type` calls `pytest.skip`. The tests then report skips, not failures. The output files are committed, so this happens only if `outputs/` has been cleared. In that case, run the extractor first.
- **INV-06 (scanned bonus PDF) was not attempted.** It has no text layer. pdfplumber finds no words on page 1, and the extractor raises `unknown Kessler layout`. No output was produced for it.
