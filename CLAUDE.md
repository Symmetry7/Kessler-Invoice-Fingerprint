# \# Kessler invoice fingerprint

# 

# Python extractor and validator for PDFs from one supplier (Kessler Industrietechnik GmbH).

# I will be asked to change this code live in an interview, so simple code I can explain beats clever code.

# 

# \## Commands

# \- Extract: `python extract.py pack/<file>.pdf` writes `outputs/<pdf name without .pdf>.json`

# \- Validate: `python validate.py outputs/` writes `outputs/validation\_report.md`

# \- Test: `python -m pytest tests/ -q`

# 

# \## Source of truth

# \- Brief: `PLAN.md`, section "Required by the brief"

# \- Format: `pack/output\_schema.json`. The field descriptions contain rules.

# \- Correct answer for INV-01: `pack/INV-01\_expected\_output.json`

# \- If a schema description, a business rule and the PDF seem to conflict, stop and ask me.

# 

# \## Business rules

# 1\. Extract what is printed. Never silently fix a value. Report inconsistencies in validation.

# 2\. German amounts (`1.234,56`) become plain numbers (`1234.56`). Dates become `YYYY-MM-DD`.

# 3\. `unit\_price` is per `price\_unit` (PE column). 1 if not printed.

# 4\. Credit notes have negative line totals and totals.

# 5\. Extra lines under an item (batch, note, reference) belong to that item's `description`, joined with single spaces.

# 6\. Carry-overs, sub-totals and repeated headers are never line items.

# 7\. A discount shown as its own row is applied to its item (`discount\_percent`, discounted `line\_total`). It is never a separate item.

# 8\. Skonto is informational: report it in `cash\_discount`, never subtract it.

# 9\. `buyer.name` is the company name only, with no department or attention line.

# 

# \## Structure

# \- `core/`: generic helpers only (numbers, dates, PDF words, JSON writing). No Kessler-specific text here.

# \- `suppliers/kessler/`: anchors, column rules and one parser file per layout.

# \- Adding a layout must not require editing another layout's parser.

# \- `validate.py` reads only the JSON files and shares no parsing code with the extractor.

# \- Use `decimal.Decimal` for validator arithmetic.

# \- Read PDF words with coordinates. Do not parse line items from flattened text.

# 

# \## Working rules

# \- Work on one document at a time. Show a plan and wait for my approval before large changes.

# \- Do not change code just to make a validation check pass. A FAIL caused by the document is a correct result.

# \- Done means I can see the evidence: tests run, JSON compared with the PDF, values quoted.

# \- Do not hard-code values from a specific invoice.

# \- Commit only when I ask.

# \- Do not write or edit `FAILURE\_LOG.md`, `AI\_USAGE.md` or `MARKING\_NOTES.md`. I write those myself.

# \- When you or I find a bug, state plainly what went wrong and how it was noticed, so I can log it.

# \- Never invent a failure, test result or value.

