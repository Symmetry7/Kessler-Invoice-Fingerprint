# AI usage

I used Claude (chat) and Claude Code for planning, coding, review, explanations and writing the documentation. That includes the final versions of `README.md`, `MARKING_NOTES.md`, `FAILURE_LOG.md` and this file. Claude Code wrote those final versions from the repository and from facts and events I supplied. I did not write these documents independently.

## Tools used

| Tool | What I used it for |
|---|---|
| Claude (chat) | Understanding the brief, reviewing the assignment pack, planning, checking invoice arithmetic, explaining concepts, reviewing Claude Code's summaries and output, and drafting the starter templates and prompts. It also drafted my local working files for the plan and the prompts. Those files are not part of the repository. |
| Claude Code | Inspecting PDF word coordinates, planning and writing the extractor (`core/`, `suppliers/kessler/`), the validator (`validate.py`) and the tests (`tests/`), reviewing and explaining the code, comparing the full JSON output with the PDFs, running from a clean state, and writing the final versions of the four Markdown documents. The six code commits from `285ed92` ("Add classic parser for INV-01") to `2868c74` ("Add validator and validation report") have the trailer `Co-Authored-By: Claude Opus 5.5`. |

I used no AI tools other than Claude (chat) and Claude Code.

## Example 1: AI answer that was wrong or incomplete

**Document:** Classic layout (INV-01 to INV-04). This affected the header label and the line-item columns.

**What the AI said or did:** Claude Code's scaffold summary used the document-number label `Rechnungsnr.` and planned fixed x-ranges for the table columns.

**What was wrong or missing:** The PDFs print `Rechnungs-Nr.` (and `Gutschrift-Nr.` on the credit note). Fixed x-ranges would also stop working when column positions change. The INV-05 layout uses a different column order and positions.

**How I found out:** Claude chat flagged both problems while reviewing Claude Code's scaffold summary against the PDF text.

**What I did about it:** I had both problems corrected before any code was committed. The label is now `anchors.DOCUMENT_NUMBER = {"invoice": "Rechnungs-Nr.", "credit_note": "Gutschrift-Nr."}`. Columns are read from the `x0` of each header word on each page (`read_line_items` in both layout files). `columns.py` stores only the mapping from header labels to field names. See `FAILURE_LOG.md`, entry 2.

## Example 2: AI answer that was wrong or incomplete

**Document:** INV-04, validation check V2

**What the AI said or did:** Claude chat, and a local planning file it drafted, said the INV-04 V2 difference for 19% would be `+36.00`.

**What was wrong or missing:** The validator defines difference as printed minus expected. The printed net for 19% is `5213.22` and the lines add up to `5249.22`, so the correct difference is `-36.00`. Only V1 line 7 is `+36.00` (printed `1284.52`, expected `1248.52`).

**How I found out:** Claude Code's report showed `difference -36.00` for V2 at 19%. Claude chat identified the discrepancy during review.

**What I did about it:** I kept the validator unchanged and treated `-36.00` as correct, following the report's convention "Difference = printed − expected". See `FAILURE_LOG.md`, entry 6.

## How I checked AI-written code

- I read Claude Code's plans and summaries before approving them.
- I checked selected values from the PDFs against the test values and the output JSON.
- I ran the test command (`python -m pytest tests/ -q`) before each commit.
- Claude Code compared the full JSON output with the PDFs and ran the project from a clean state. I did not do those two checks myself.
