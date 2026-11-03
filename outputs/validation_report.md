# Validation report

Folder: `outputs`. Documents: 5. Tolerance ±0.01 (a difference of exactly 0.01 passes). Difference = printed − expected. Numbers are shown to at most 4 decimal places; PASS/FAIL is decided on unrounded values.

## Summary

| Document | V1 | V2 | V3 | V4 | V5 | V6 | V7 | X1 (extra) |
|---|---|---|---|---|---|---|---|---|
| INV-01_RE-2026-10418.json | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-02_RE-2026-10431.json | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-03_GS-2026-00872.json | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-04_RE-2026-10457.json | FAIL | FAIL | PASS | PASS | PASS | PASS | PASS | PASS |
| INV-05_2026-R-00117.json | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

## Checks

- **V1** Line totals: quantity × unit_price ÷ price_unit × (1 − discount)
- **V2** Per VAT rate: sum of line totals equals net_by_vat_rate
- **V3** Per VAT rate: net × rate equals vat_by_vat_rate
- **V4** net_total + vat_total equals gross_total
- **V5** Supplier VAT ID is DE + 9 digits
- **V6** Dates valid; due_date not before document_date
- **V7** Signs: credit notes negative, invoices positive (cash_discount.amount excluded)
- **X1** Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total

## Note on V2

When a layout prints only a total net and no net per VAT rate, the extractor derives `net_by_vat_rate` from the line totals. V2 then compares the line totals with their own sum and proves little. For those documents X1 (per-rate nets add up to the printed `net_total`, per-rate VAT adds up to the printed `vat_total`) is the useful evidence.

## INV-01_RE-2026-10418.json

### V1 PASS: Line totals: quantity × unit_price ÷ price_unit × (1 − discount)
- PASS line 1: 24.0 × 8.45 ÷ 1.0 × (1 − 0%): expected 202.80, printed 202.8, difference +0.00
- PASS line 2: 50.0 × 1.92 ÷ 1.0 × (1 − 0%): expected 96.00, printed 96.0, difference +0.00
- PASS line 3: 6.0 × 46.8 ÷ 1.0 × (1 − 0%): expected 280.8, printed 280.8, difference +0.0
- PASS line 4: 4.0 × 38.15 ÷ 1.0 × (1 − 5.0%): expected 144.9700, printed 144.97, difference +0.0000
- PASS line 5: 400.0 × 14.6 ÷ 100.0 × (1 − 0%): expected 58.4, printed 58.4, difference +0.0
- PASS line 6: 1.0 × 18.5 ÷ 1.0 × (1 − 0%): expected 18.5, printed 18.5, difference +0.0

### V2 PASS: Per VAT rate: sum of line totals equals net_by_vat_rate
- PASS rate 19%: sum of line totals: expected 801.47, printed 801.47, difference +0.00

### V3 PASS: Per VAT rate: net × rate equals vat_by_vat_rate
- PASS rate 19%: 801.47 × 19%: expected 152.2793, printed 152.28, difference +0.0007

### V4 PASS: net_total + vat_total equals gross_total
- PASS net_total 801.47 + vat_total 152.28: expected 953.75, printed 953.75, difference +0.00

### V5 PASS: Supplier VAT ID is DE + 9 digits
- PASS supplier vat_id 'DE287364519' is DE + 9 digits

### V6 PASS: Dates valid; due_date not before document_date
- PASS document_date '2026-10-06' is a valid YYYY-MM-DD date
- PASS service_date '2026-10-02' is a valid YYYY-MM-DD date
- PASS due_date '2026-11-05' is a valid YYYY-MM-DD date
- PASS cash_discount.until '2026-10-16' is a valid YYYY-MM-DD date
- PASS due_date 2026-11-05 is not before document_date 2026-10-06

### V7 PASS: Signs: credit notes negative, invoices positive (cash_discount.amount excluded)
- PASS line 1 line_total 202.8 is positive (invoice)
- PASS line 2 line_total 96.0 is positive (invoice)
- PASS line 3 line_total 280.8 is positive (invoice)
- PASS line 4 line_total 144.97 is positive (invoice)
- PASS line 5 line_total 58.4 is positive (invoice)
- PASS line 6 line_total 18.5 is positive (invoice)
- PASS net_by_vat_rate[19] 801.47 is positive (invoice)
- PASS vat_by_vat_rate[19] 152.28 is positive (invoice)
- PASS net_total 801.47 is positive (invoice)
- PASS vat_total 152.28 is positive (invoice)
- PASS gross_total 953.75 is positive (invoice)

### X1 PASS: Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total
- PASS sum of net_by_vat_rate (801.47) vs net_total: expected 801.47, printed 801.47, difference +0.00
- PASS sum of vat_by_vat_rate (152.28) vs vat_total: expected 152.28, printed 152.28, difference +0.00

## INV-02_RE-2026-10431.json

### V1 PASS: Line totals: quantity × unit_price ÷ price_unit × (1 − discount)
- PASS line 10: 12.0 × 8.45 ÷ 1.0 × (1 − 0%): expected 101.40, printed 101.4, difference +0.00
- PASS line 20: 1.0 × 10.9 ÷ 1.0 × (1 − 10.0%): expected 9.81, printed 9.81, difference +0.00
- PASS line 30: 1000.0 × 14.6 ÷ 100.0 × (1 − 0%): expected 146.0, printed 146.0, difference +0.0
- PASS line 40: 500.0 × 3.85 ÷ 100.0 × (1 − 0%): expected 19.25, printed 19.25, difference +0.00
- PASS line 50: 200.0 × 1.95 ÷ 100.0 × (1 − 10.0%): expected 3.510, printed 3.51, difference +0.000
- PASS line 60: 12.0 × 46.8 ÷ 1.0 × (1 − 5.0%): expected 533.520, printed 533.52, difference +0.000
- PASS line 70: 12.5 × 12.4 ÷ 1.0 × (1 − 5.0%): expected 147.250, printed 147.25, difference +0.000
- PASS line 80: 6.0 × 6.75 ÷ 1.0 × (1 − 0%): expected 40.50, printed 40.5, difference +0.00
- PASS line 90: 2.0 × 34.9 ÷ 1.0 × (1 − 0%): expected 69.8, printed 69.8, difference +0.0
- PASS line 100: 1.0 × 38.15 ÷ 1.0 × (1 − 0%): expected 38.15, printed 38.15, difference +0.00
- PASS line 110: 2.0 × 112.9 ÷ 1.0 × (1 − 5.0%): expected 214.510, printed 214.51, difference +0.000
- PASS line 120: 10.0 × 96.3 ÷ 1.0 × (1 − 0%): expected 963.0, printed 963.0, difference +0.0
- PASS line 130: 10.0 × 9.85 ÷ 1.0 × (1 − 0%): expected 98.50, printed 98.5, difference +0.00
- PASS line 140: 12.0 × 8.45 ÷ 1.0 × (1 − 10.0%): expected 91.260, printed 91.26, difference +0.000
- PASS line 150: 12.0 × 10.9 ÷ 1.0 × (1 − 5.0%): expected 124.260, printed 124.26, difference +0.000
- PASS line 160: 1500.0 × 14.6 ÷ 100.0 × (1 − 0%): expected 219.0, printed 219.0, difference +0.0
- PASS line 170: 1500.0 × 3.85 ÷ 100.0 × (1 − 5.0%): expected 54.8625, printed 54.86, difference -0.0025
- PASS line 180: 1000.0 × 1.95 ÷ 100.0 × (1 − 0%): expected 19.50, printed 19.5, difference +0.00
- PASS line 190: 20.0 × 46.8 ÷ 1.0 × (1 − 0%): expected 936.0, printed 936.0, difference +0.0
- PASS line 200: 5.0 × 49.8 ÷ 1.0 × (1 − 0%): expected 249.0, printed 249.0, difference +0.0
- PASS line 210: 6.0 × 6.75 ÷ 1.0 × (1 − 0%): expected 40.50, printed 40.5, difference +0.00
- PASS line 220: 25.0 × 7.2 ÷ 1.0 × (1 − 0%): expected 180.0, printed 180.0, difference +0.0
- PASS line 230: 2.0 × 38.15 ÷ 1.0 × (1 − 0%): expected 76.30, printed 76.3, difference +0.00
- PASS line 240: 1.0 × 112.9 ÷ 1.0 × (1 − 0%): expected 112.9, printed 112.9, difference +0.0
- PASS line 250: 6.0 × 96.3 ÷ 1.0 × (1 − 0%): expected 577.8, printed 577.8, difference +0.0
- PASS line 260: 4.0 × 9.85 ÷ 1.0 × (1 − 0%): expected 39.40, printed 39.4, difference +0.00

### V2 PASS: Per VAT rate: sum of line totals equals net_by_vat_rate
- PASS rate 19%: sum of line totals: expected 4787.18, printed 4787.18, difference +0.00
- PASS rate 7%: sum of line totals: expected 318.8, printed 318.8, difference +0.0

### V3 PASS: Per VAT rate: net × rate equals vat_by_vat_rate
- PASS rate 19%: 4787.18 × 19%: expected 909.5642, printed 909.56, difference -0.0042
- PASS rate 7%: 318.8 × 7%: expected 22.316, printed 22.32, difference +0.004

### V4 PASS: net_total + vat_total equals gross_total
- PASS net_total 5105.98 + vat_total 931.88: expected 6037.86, printed 6037.86, difference +0.00

### V5 PASS: Supplier VAT ID is DE + 9 digits
- PASS supplier vat_id 'DE287364519' is DE + 9 digits

### V6 PASS: Dates valid; due_date not before document_date
- PASS document_date '2026-10-09' is a valid YYYY-MM-DD date
- PASS service_date '2026-10-07' is a valid YYYY-MM-DD date
- PASS due_date '2026-11-08' is a valid YYYY-MM-DD date
- PASS cash_discount.until '2026-10-19' is a valid YYYY-MM-DD date
- PASS due_date 2026-11-08 is not before document_date 2026-10-09

### V7 PASS: Signs: credit notes negative, invoices positive (cash_discount.amount excluded)
- PASS line 10 line_total 101.4 is positive (invoice)
- PASS line 20 line_total 9.81 is positive (invoice)
- PASS line 30 line_total 146.0 is positive (invoice)
- PASS line 40 line_total 19.25 is positive (invoice)
- PASS line 50 line_total 3.51 is positive (invoice)
- PASS line 60 line_total 533.52 is positive (invoice)
- PASS line 70 line_total 147.25 is positive (invoice)
- PASS line 80 line_total 40.5 is positive (invoice)
- PASS line 90 line_total 69.8 is positive (invoice)
- PASS line 100 line_total 38.15 is positive (invoice)
- PASS line 110 line_total 214.51 is positive (invoice)
- PASS line 120 line_total 963.0 is positive (invoice)
- PASS line 130 line_total 98.5 is positive (invoice)
- PASS line 140 line_total 91.26 is positive (invoice)
- PASS line 150 line_total 124.26 is positive (invoice)
- PASS line 160 line_total 219.0 is positive (invoice)
- PASS line 170 line_total 54.86 is positive (invoice)
- PASS line 180 line_total 19.5 is positive (invoice)
- PASS line 190 line_total 936.0 is positive (invoice)
- PASS line 200 line_total 249.0 is positive (invoice)
- PASS line 210 line_total 40.5 is positive (invoice)
- PASS line 220 line_total 180.0 is positive (invoice)
- PASS line 230 line_total 76.3 is positive (invoice)
- PASS line 240 line_total 112.9 is positive (invoice)
- PASS line 250 line_total 577.8 is positive (invoice)
- PASS line 260 line_total 39.4 is positive (invoice)
- PASS net_by_vat_rate[19] 4787.18 is positive (invoice)
- PASS net_by_vat_rate[7] 318.8 is positive (invoice)
- PASS vat_by_vat_rate[19] 909.56 is positive (invoice)
- PASS vat_by_vat_rate[7] 22.32 is positive (invoice)
- PASS net_total 5105.98 is positive (invoice)
- PASS vat_total 931.88 is positive (invoice)
- PASS gross_total 6037.86 is positive (invoice)

### X1 PASS: Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total
- PASS sum of net_by_vat_rate (4787.18 + 318.8) vs net_total: expected 5105.98, printed 5105.98, difference +0.00
- PASS sum of vat_by_vat_rate (909.56 + 22.32) vs vat_total: expected 931.88, printed 931.88, difference +0.00

## INV-03_GS-2026-00872.json

### V1 PASS: Line totals: quantity × unit_price ÷ price_unit × (1 − discount)
- PASS line 1: 2.0 × 112.9 ÷ 1.0 × (1 − 0%) × −1 (credit note): expected -225.8, printed -225.8, difference +0.0
- PASS line 2: 12.5 × 12.4 ÷ 1.0 × (1 − 0%) × −1 (credit note): expected -155.0, printed -155.0, difference +0.0
- PASS line 3: 500.0 × 3.85 ÷ 100.0 × (1 − 0%) × −1 (credit note): expected -19.25, printed -19.25, difference +0.00

### V2 PASS: Per VAT rate: sum of line totals equals net_by_vat_rate
- PASS rate 19%: sum of line totals: expected -400.05, printed -400.05, difference +0.00

### V3 PASS: Per VAT rate: net × rate equals vat_by_vat_rate
- PASS rate 19%: -400.05 × 19%: expected -76.0095, printed -76.01, difference -0.0005

### V4 PASS: net_total + vat_total equals gross_total
- PASS net_total -400.05 + vat_total -76.01: expected -476.06, printed -476.06, difference +0.00

### V5 PASS: Supplier VAT ID is DE + 9 digits
- PASS supplier vat_id 'DE287364519' is DE + 9 digits

### V6 PASS: Dates valid; due_date not before document_date
- PASS document_date '2026-10-12' is a valid YYYY-MM-DD date

### V7 PASS: Signs: credit notes negative, invoices positive (cash_discount.amount excluded)
- PASS line 1 line_total -225.8 is negative (credit_note)
- PASS line 2 line_total -155.0 is negative (credit_note)
- PASS line 3 line_total -19.25 is negative (credit_note)
- PASS net_by_vat_rate[19] -400.05 is negative (credit_note)
- PASS vat_by_vat_rate[19] -76.01 is negative (credit_note)
- PASS net_total -400.05 is negative (credit_note)
- PASS vat_total -76.01 is negative (credit_note)
- PASS gross_total -476.06 is negative (credit_note)

### X1 PASS: Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total
- PASS sum of net_by_vat_rate (-400.05) vs net_total: expected -400.05, printed -400.05, difference +0.00
- PASS sum of vat_by_vat_rate (-76.01) vs vat_total: expected -76.01, printed -76.01, difference +0.00

## INV-04_RE-2026-10457.json

### V1 FAIL: Line totals: quantity × unit_price ÷ price_unit × (1 − discount)
- PASS line 1: 4.0 × 96.3 ÷ 1.0 × (1 − 0%): expected 385.2, printed 385.2, difference +0.0
- PASS line 2: 8.0 × 112.9 ÷ 1.0 × (1 − 5.0%): expected 858.040, printed 858.04, difference +0.000
- PASS line 3: 1000.0 × 14.6 ÷ 100.0 × (1 − 0%): expected 146.0, printed 146.0, difference +0.0
- PASS line 4: 1000.0 × 1.95 ÷ 100.0 × (1 − 0%): expected 19.50, printed 19.5, difference +0.00
- PASS line 5: 37.5 × 7.2 ÷ 1.0 × (1 − 0%): expected 270.0, printed 270.0, difference +0.0
- PASS line 6: 24.0 × 6.75 ÷ 1.0 × (1 − 0%): expected 162.00, printed 162.0, difference +0.00
- FAIL line 7: 26.0 × 48.02 ÷ 1.0 × (1 − 0%): expected 1248.52, printed 1284.52, difference +36.00
- PASS line 8: 36.0 × 9.85 ÷ 1.0 × (1 − 10.0%): expected 319.140, printed 319.14, difference +0.000
- PASS line 9: 40.0 × 10.9 ÷ 1.0 × (1 − 3.0%): expected 422.920, printed 422.92, difference +0.000
- PASS line 10: 6.0 × 38.15 ÷ 1.0 × (1 − 0%): expected 228.90, printed 228.9, difference +0.00
- PASS line 11: 50.0 × 12.4 ÷ 1.0 × (1 − 5.0%): expected 589.000, printed 589.0, difference +0.000
- PASS line 12: 60.0 × 8.45 ÷ 1.0 × (1 − 0%): expected 507.00, printed 507.0, difference +0.00
- PASS line 13: 1000.0 × 3.85 ÷ 100.0 × (1 − 0%): expected 38.50, printed 38.5, difference +0.00
- PASS line 14: 2.0 × 34.9 ÷ 1.0 × (1 − 0%): expected 69.8, printed 69.8, difference +0.0
- PASS line 15: 1.0 × 18.5 ÷ 1.0 × (1 − 0%): expected 18.5, printed 18.5, difference +0.0

### V2 FAIL: Per VAT rate: sum of line totals equals net_by_vat_rate
- FAIL rate 19%: sum of line totals: expected 5249.22, printed 5213.22, difference -36.00
- PASS rate 7%: sum of line totals: expected 69.8, printed 69.8, difference +0.0

### V3 PASS: Per VAT rate: net × rate equals vat_by_vat_rate
- PASS rate 19%: 5213.22 × 19%: expected 990.5118, printed 990.51, difference -0.0018
- PASS rate 7%: 69.8 × 7%: expected 4.886, printed 4.89, difference +0.004

### V4 PASS: net_total + vat_total equals gross_total
- PASS net_total 5283.02 + vat_total 995.4: expected 6278.42, printed 6278.42, difference +0.00

### V5 PASS: Supplier VAT ID is DE + 9 digits
- PASS supplier vat_id 'DE287364519' is DE + 9 digits

### V6 PASS: Dates valid; due_date not before document_date
- PASS document_date '2026-10-14' is a valid YYYY-MM-DD date
- PASS service_date '2026-10-13' is a valid YYYY-MM-DD date
- PASS due_date '2026-11-13' is a valid YYYY-MM-DD date
- PASS cash_discount.until '2026-10-21' is a valid YYYY-MM-DD date
- PASS due_date 2026-11-13 is not before document_date 2026-10-14

### V7 PASS: Signs: credit notes negative, invoices positive (cash_discount.amount excluded)
- PASS line 1 line_total 385.2 is positive (invoice)
- PASS line 2 line_total 858.04 is positive (invoice)
- PASS line 3 line_total 146.0 is positive (invoice)
- PASS line 4 line_total 19.5 is positive (invoice)
- PASS line 5 line_total 270.0 is positive (invoice)
- PASS line 6 line_total 162.0 is positive (invoice)
- PASS line 7 line_total 1284.52 is positive (invoice)
- PASS line 8 line_total 319.14 is positive (invoice)
- PASS line 9 line_total 422.92 is positive (invoice)
- PASS line 10 line_total 228.9 is positive (invoice)
- PASS line 11 line_total 589.0 is positive (invoice)
- PASS line 12 line_total 507.0 is positive (invoice)
- PASS line 13 line_total 38.5 is positive (invoice)
- PASS line 14 line_total 69.8 is positive (invoice)
- PASS line 15 line_total 18.5 is positive (invoice)
- PASS net_by_vat_rate[19] 5213.22 is positive (invoice)
- PASS net_by_vat_rate[7] 69.8 is positive (invoice)
- PASS vat_by_vat_rate[19] 990.51 is positive (invoice)
- PASS vat_by_vat_rate[7] 4.89 is positive (invoice)
- PASS net_total 5283.02 is positive (invoice)
- PASS vat_total 995.4 is positive (invoice)
- PASS gross_total 6278.42 is positive (invoice)

### X1 PASS: Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total
- PASS sum of net_by_vat_rate (5213.22 + 69.8) vs net_total: expected 5283.02, printed 5283.02, difference +0.00
- PASS sum of vat_by_vat_rate (990.51 + 4.89) vs vat_total: expected 995.40, printed 995.4, difference +0.00

## INV-05_2026-R-00117.json

### V1 PASS: Line totals: quantity × unit_price ÷ price_unit × (1 − discount)
- PASS line 1: 30.0 × 8.69 ÷ 1.0 × (1 − 0%): expected 260.70, printed 260.7, difference +0.00
- PASS line 2: 4.0 × 116.4 ÷ 1.0 × (1 − 3.0%): expected 451.632, printed 451.63, difference -0.002
- PASS line 3: 600.0 × 0.152 ÷ 1.0 × (1 − 0%): expected 91.200, printed 91.2, difference +0.000
- PASS line 4: 12.0 × 10.15 ÷ 1.0 × (1 − 0%): expected 121.80, printed 121.8, difference +0.00
- PASS line 5: 1.0 × 49.8 ÷ 1.0 × (1 − 0%): expected 49.8, printed 49.8, difference +0.0

### V2 PASS: Per VAT rate: sum of line totals equals net_by_vat_rate
- PASS rate 19%: sum of line totals: expected 925.33, printed 925.33, difference +0.00
- PASS rate 7%: sum of line totals: expected 49.8, printed 49.8, difference +0.0

### V3 PASS: Per VAT rate: net × rate equals vat_by_vat_rate
- PASS rate 19%: 925.33 × 19%: expected 175.8127, printed 175.81, difference -0.0027
- PASS rate 7%: 49.8 × 7%: expected 3.486, printed 3.49, difference +0.004

### V4 PASS: net_total + vat_total equals gross_total
- PASS net_total 975.13 + vat_total 179.3: expected 1154.43, printed 1154.43, difference +0.00

### V5 PASS: Supplier VAT ID is DE + 9 digits
- PASS supplier vat_id 'DE287364519' is DE + 9 digits

### V6 PASS: Dates valid; due_date not before document_date
- PASS document_date '2026-10-19' is a valid YYYY-MM-DD date
- PASS service_date '2026-10-16' is a valid YYYY-MM-DD date
- PASS due_date '2026-11-18' is a valid YYYY-MM-DD date
- PASS due_date 2026-11-18 is not before document_date 2026-10-19

### V7 PASS: Signs: credit notes negative, invoices positive (cash_discount.amount excluded)
- PASS line 1 line_total 260.7 is positive (invoice)
- PASS line 2 line_total 451.63 is positive (invoice)
- PASS line 3 line_total 91.2 is positive (invoice)
- PASS line 4 line_total 121.8 is positive (invoice)
- PASS line 5 line_total 49.8 is positive (invoice)
- PASS net_by_vat_rate[19] 925.33 is positive (invoice)
- PASS net_by_vat_rate[7] 49.8 is positive (invoice)
- PASS vat_by_vat_rate[19] 175.81 is positive (invoice)
- PASS vat_by_vat_rate[7] 3.49 is positive (invoice)
- PASS net_total 975.13 is positive (invoice)
- PASS vat_total 179.3 is positive (invoice)
- PASS gross_total 1154.43 is positive (invoice)

### X1 PASS: Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total
- PASS sum of net_by_vat_rate (925.33 + 49.8) vs net_total: expected 975.13, printed 975.13, difference +0.00
- PASS sum of vat_by_vat_rate (175.81 + 3.49) vs vat_total: expected 179.30, printed 179.3, difference +0.00
