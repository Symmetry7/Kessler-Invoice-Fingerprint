# Failure log

## 1. Price and price unit merged into one word

**Document / area:** INV-01, `core/pdf_words.py`

**What went wrong:** pdfplumber's default word grouping (`x_tolerance=3`) merged the unit price and the PE value on INV-01 line 5 into one word, `14,60100`. As a result, no `price_unit` value could be read from the PE column.

**How it was noticed:** Claude Code found `14,60100` while inspecting word coordinates during planning, before the parser was written.

**What changed:** `page_rows` in `core/pdf_words.py` calls `extract_words(x_tolerance=X_TOLERANCE)` with `X_TOLERANCE = 1.5`. A code comment explains this.

**How the fix was verified:** A word comparison confirmed that `14,60` and `100` are separate words with `x_tolerance=1.5`. Line 5 has `unit_price` `14.6` and `price_unit` `100.0`, and `tests/test_inv01.py` matches `pack/INV-01_expected_output.json`. On 2026-11-04, Claude Code repeated the comparison on page 1 of INV-01. The default setting gave `['14,60100']`, and `x_tolerance=1.5` gave `['14,60', '100']`.

## 2. Scaffold summary used a wrong label and fixed column positions

**Document / area:** Project scaffold, `suppliers/kessler/anchors.py`, `suppliers/kessler/columns.py`

**What went wrong:** Claude Code's scaffold summary used the label `Rechnungsnr.` and planned fixed x-ranges for the table columns. The PDFs print `Rechnungs-Nr.`. Fixed x-ranges would also stop working when columns move, and they do move in INV-05. This was never committed.

**How it was noticed:** Claude chat reviewed Claude Code's scaffold summary against the PDF text and flagged both problems.

**What changed:** The label and column approach were corrected before any code was committed. `anchors.DOCUMENT_NUMBER` uses `"Rechnungs-Nr."` for invoices and `"Gutschrift-Nr."` for credit notes. `columns.py` maps header labels to fields only: "Column positions are not stored here; they are read from each page's header row." `read_line_items` in each layout builds the columns from the `x0` of each header word on that page.

**How the fix was verified:** `Rechnungsnr` appears nowhere in the git history. `find_label` finds `Rechnungs-Nr.` on pages 1 to 3 of INV-02 (`test_inv02_repeated_labels_cannot_overwrite_values`). All document tests pass, including INV-05, which has a different column order.

## 3. Optional header fields planned as required

**Document / area:** Planning for header fields `service_date`, `due_date` and `cash_discount`

**What went wrong:** My Claude chat prompt and a Claude Code plan both treated `service_date`, `due_date` and `cash_discount` as required. `pack/output_schema.json` allows `null` for all three ("null if not printed"). This was a planning error. It was corrected before those parser changes, so it never existed in committed code.

**How it was noticed:** Claude Code raised the required-field rule as a decision to confirm. Claude chat then compared it with the schema.

**What changed:** The rule became: a field that is not printed is `null`, and a field that is printed but cannot be parsed raises an error. In the classic layout, `optional_date` returns `None` when the label is missing and calls `parse_de_date` when it is present. `parse_de_date` raises `ValueError` for an invalid date. `read_cash_discount` returns `None` when no `Skonto` row exists and raises `Skonto row not understood` for an unknown wording.

**How the fix was verified:** `outputs/INV-03_GS-2026-00872.json` has `service_date`, `due_date` and `cash_discount` set to `null` and passes the schema test in `tests/test_inv03.py`. `test_parse_de_date_invalid_raises` and `test_skonto_not_understood_raises` cover the error cases.

## 4. Wrong word widths in a new test fixture

**Document / area:** `tests/test_inv05.py`, hand-made rows for the 2026 layout

**What went wrong:** In a new fixture for the 2026 table, the words had the wrong width. One amount's centre therefore fell into the wrong column, leaving a cell that started with the `€` word. The test raised `could not convert string to float: '€'`.

**How it was noticed:** Claude Code reported the failing test during the INV-05 test work.

**What changed:** Only the fixture changed. `make_rows` gives each word a width of 5, and the x-positions put the centre of each right-aligned amount in the same column as in the PDF. The parser did not change.

**How the fix was verified:** `test_discount_row_is_applied_to_item_above` passes and gives `discount_percent` `3.0` and `line_total` `451.63`. The original failing fixture was not committed. The repository contains only the corrected fixture and its comment explaining the word width.

## 5. Console encoding corrupted a coordinate dump

**Document / area:** pdfplumber coordinate dumps used to write the test values

**What went wrong:** A coordinate dump showed `ü`, `ß` and `·` as `�`. This was a console display problem, not a parser bug. Values copied from that output into tests would have contained wrong characters, for example in `Hafenstraße`, `Linearführungswagen` or the `·` separator.

**How it was noticed:** Claude Code reported the corrupted characters in its session.

**What changed:** The coordinates were dumped again with UTF-8 output before any test values were copied. The parser did not change.

**How the fix was verified:** The UTF-8 dump showed the correct characters. The tests compare strings such as `"Hafenstraße 88"` and `"Linearführungswagen HGH25CA"` with the extractor output, and all of them pass. A UTF-8 check on 2026-11-04 confirmed that the text of INV-01 contains `ü`, `ß` and `·`.

## 6. Wrong sign expected for the INV-04 V2 difference

**Document / area:** `validate.py`, V2 on INV-04

**What went wrong:** Claude chat and a local planning file said the INV-04 V2 difference for 19% would be `+36.00`. The validator defines difference as printed minus expected. The printed net is `5213.22` and the lines add up to `5249.22`, so the correct difference is `-36.00`.

**How it was noticed:** Claude Code's report showed `FAIL rate 19%: sum of line totals: expected 5249.22, printed 5213.22, difference -36.00`. Claude chat identified the discrepancy with the expected `+36.00` during review.

**What changed:** The code did not change. The validator's convention (`compare`: "Difference is printed minus expected") is correct, and the report header states it. The expectation was corrected to `-36.00`.

**How the fix was verified:** 5213.22 − 5249.22 = −36.00. Under the same convention, V1 line 7 is `+36.00` (printed `1284.52`, expected `1248.52`), as the report shows. `test_format_at_most_four_decimals_and_signed_difference` and `test_v1_fail_line_names_line_expected_printed_and_signed_difference` test the sign format.

## 7. Assignment folder named `packs` instead of `pack`

**Document / area:** Project setup, `pack/`

**What went wrong:** I named the folder `packs` instead of `pack`, so the file check failed.

**How it was noticed:** The file check failed in my terminal session.

**What changed:** I renamed the folder to `pack`.

**How the fix was verified:** The check passed and returned a count of 8. The rename and the failing check are not recorded in the repository. `pack/` now contains the 8 assignment files: six PDFs (INV-01 to INV-06), `INV-01_expected_output.json` and `output_schema.json`.

## 8. Git treated PDFs as text

**Document / area:** Git, `.gitattributes`

**What went wrong:** Git warnings in my terminal session showed that some PDFs were being treated as text. Line-ending conversion or text diffs could change or misreport binary files.

**How it was noticed:** Git printed the warnings. They are not recorded in the repository.

**What changed:** I added `.gitattributes` with `*.pdf binary`, in commit `97cf517` ("Project skeleton").

**How the fix was verified:** I confirmed the setting with `git check-attr`. On 2026-11-04, `git check-attr -a pack/INV-01_RE-2026-10418.pdf` reported `binary: set`, `diff: unset`, `merge: unset` and `text: unset`.

## 9. Documentation overstated the extra check X1

**Document / area:** `README.md` and `MARKING_NOTES.md` drafts, check X1 in `validate.py`

**What went wrong:** While drafting the documentation, Claude Code first described X1 as generally useful evidence. In the current output, the extractor calculates `vat_total` as the sum of `vat_by_vat_rate`. In the classic layout, it also calculates `net_total` as the sum of `net_by_vat_rate`. X1 checks those same sums, so in those cases it cannot fail.

**How it was noticed:** Claude Code re-read `parse()` in `layout_classic.py` and `layout_2026.py`. Only INV-05's net half compares two independent values: the printed `Summe netto` and the per-rate nets derived from the line totals.

**What changed:** The wording was corrected. The documentation now says X1 is meaningful only for the net half on the 2026 layout. No code changed.

**How the fix was verified:** Both `parse()` functions were compared with `check_x1` in `validate.py`. Classic `net_total` and `vat_total` are calculated with `round(sum(...), 2)`. The 2026 `vat_total` uses the same calculation, and the 2026 `net_total` is `euro_amount` of the `Summe netto` row.
