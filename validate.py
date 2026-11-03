"""Usage: python validate.py outputs/  ->  outputs/validation_report.md

Reads only the extracted JSON files in the given folder. Shares no code with the extractor.
Each check returns a list of (passed, message) lines; a check passes when every line passes.
"""
import json
import re
import sys
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

TOL = Decimal("0.01")
REPORT_NAME = "validation_report.md"
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
VAT_ID_RE = re.compile(r"DE\d{9}")


def load_doc(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f, parse_float=Decimal, parse_int=Decimal)


def fmt(value):
    """Plain number with at most 4 decimal places, so divisions don't print long values."""
    if value.as_tuple().exponent < -4:
        value = value.quantize(Decimal("0.0001"), ROUND_HALF_UP)
    return f"{value:f}"


def fmt_diff(value):
    text = fmt(value)
    return text if text.startswith("-") else "+" + text


def compare(label, expected, printed):
    """Difference is printed minus expected. The decision uses unrounded Decimals."""
    diff = printed - expected
    return (abs(diff) <= TOL,
            f"{label}: expected {fmt(expected)}, printed {fmt(printed)}, difference {fmt_diff(diff)}")


def check_v1(doc):
    """Each line: quantity x unit_price / price_unit x (1 - discount) equals line_total."""
    credit = doc["document_type"] == "credit_note"
    results = []
    for item in doc["line_items"]:
        discount = item.get("discount_percent") or Decimal(0)
        expected = item["quantity"] * item["unit_price"] / item["price_unit"] * (1 - discount / 100)
        label = (f"line {item['position']}: {fmt(item['quantity'])} × {fmt(item['unit_price'])}"
                 f" ÷ {fmt(item['price_unit'])} × (1 − {fmt(discount)}%)")
        if credit:
            expected = -expected
            label += " × −1 (credit note)"
        results.append(compare(label, expected, item["line_total"]))
    return results


def check_v2(doc):
    """Per VAT rate: sum of line_total equals net_by_vat_rate. A rate on one side only fails."""
    sums = {}
    for item in doc["line_items"]:
        rate = str(item["vat_rate"])
        sums[rate] = sums.get(rate, Decimal(0)) + item["line_total"]
    printed = doc["totals"]["net_by_vat_rate"]
    results = []
    for rate in sorted(set(sums) | set(printed)):
        if rate not in printed:
            results.append((False, f"rate {rate}%: lines sum {fmt(sums[rate])}, rate missing from net_by_vat_rate"))
        elif rate not in sums:
            results.append((False, f"rate {rate}%: net_by_vat_rate {fmt(printed[rate])}, no line items at this rate"))
        else:
            results.append(compare(f"rate {rate}%: sum of line totals", sums[rate], printed[rate]))
    return results


def check_v3(doc):
    """Per VAT rate: net x rate equals vat_by_vat_rate. A rate on one side only fails."""
    nets = doc["totals"]["net_by_vat_rate"]
    vats = doc["totals"]["vat_by_vat_rate"]
    results = []
    for rate in sorted(set(nets) | set(vats)):
        if rate not in vats:
            results.append((False, f"rate {rate}%: net {fmt(nets[rate])}, rate missing from vat_by_vat_rate"))
        elif rate not in nets:
            results.append((False, f"rate {rate}%: VAT {fmt(vats[rate])}, rate missing from net_by_vat_rate"))
        else:
            expected = nets[rate] * Decimal(rate) / 100
            results.append(compare(f"rate {rate}%: {fmt(nets[rate])} × {rate}%", expected, vats[rate]))
    return results


def check_v4(doc):
    """net_total + vat_total equals gross_total."""
    t = doc["totals"]
    label = f"net_total {fmt(t['net_total'])} + vat_total {fmt(t['vat_total'])}"
    return [compare(label, t["net_total"] + t["vat_total"], t["gross_total"])]


def check_v5(doc):
    """Supplier VAT ID is DE followed by 9 digits."""
    vat_id = doc["supplier"]["vat_id"]
    ok = isinstance(vat_id, str) and VAT_ID_RE.fullmatch(vat_id) is not None
    return [(ok, f"supplier vat_id {vat_id!r} {'is' if ok else 'is not'} DE + 9 digits")]


def parse_date(value):
    """date for a valid YYYY-MM-DD string, else None."""
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def check_v6(doc):
    """Present dates are valid YYYY-MM-DD; due_date is not before document_date."""
    cash = doc.get("cash_discount") or {}
    fields = {
        "document_date": doc.get("document_date"),
        "service_date": doc.get("service_date"),
        "due_date": doc.get("due_date"),
        "cash_discount.until": cash.get("until"),
    }
    results = []
    parsed = {}
    for name, value in fields.items():
        if value is None and name != "document_date":  # document_date is required
            continue
        parsed[name] = parse_date(value)
        ok = parsed[name] is not None
        results.append((ok, f"{name} {value!r} {'is' if ok else 'is not'} a valid YYYY-MM-DD date"))
    if parsed.get("due_date") and parsed.get("document_date"):
        ok = parsed["due_date"] >= parsed["document_date"]
        results.append((ok, f"due_date {parsed['due_date']} {'is not' if ok else 'is'} before "
                            f"document_date {parsed['document_date']}"))
    return results


def check_v7(doc):
    """Credit notes: line totals and totals negative. Invoices: positive. Zero fails.
    cash_discount.amount is not checked."""
    doc_type = doc["document_type"]
    if doc_type not in ("invoice", "credit_note"):
        return [(False, f"unknown document_type {doc_type!r}")]
    credit = doc_type == "credit_note"
    want = "negative" if credit else "positive"
    t = doc["totals"]
    amounts = [(f"line {item['position']} line_total", item["line_total"]) for item in doc["line_items"]]
    amounts += [(f"net_by_vat_rate[{rate}]", value) for rate, value in t["net_by_vat_rate"].items()]
    amounts += [(f"vat_by_vat_rate[{rate}]", value) for rate, value in t["vat_by_vat_rate"].items()]
    amounts += [(name, t[name]) for name in ("net_total", "vat_total", "gross_total")]
    results = []
    for label, value in amounts:
        ok = value < 0 if credit else value > 0
        results.append((ok, f"{label} {fmt(value)} {'is' if ok else 'is not'} {want} ({doc_type})"))
    return results


def check_x1(doc):
    """Extra, not part of V1-V7: per-rate nets add up to net_total, per-rate VAT to vat_total."""
    t = doc["totals"]
    results = []
    for by_rate, total in (("net_by_vat_rate", "net_total"), ("vat_by_vat_rate", "vat_total")):
        values = list(t[by_rate].values())
        label = f"sum of {by_rate} ({' + '.join(fmt(v) for v in values)}) vs {total}"
        results.append(compare(label, sum(values, Decimal(0)), t[total]))
    return results


CHECKS = [
    ("V1", "Line totals: quantity × unit_price ÷ price_unit × (1 − discount)", check_v1),
    ("V2", "Per VAT rate: sum of line totals equals net_by_vat_rate", check_v2),
    ("V3", "Per VAT rate: net × rate equals vat_by_vat_rate", check_v3),
    ("V4", "net_total + vat_total equals gross_total", check_v4),
    ("V5", "Supplier VAT ID is DE + 9 digits", check_v5),
    ("V6", "Dates valid; due_date not before document_date", check_v6),
    ("V7", "Signs: credit notes negative, invoices positive (cash_discount.amount excluded)", check_v7),
    ("X1", "Extra, not part of V1–V7: per-rate nets sum to net_total, per-rate VAT sums to vat_total",
     check_x1),
]


def run_check(check, doc):
    """(passed, lines). A missing or malformed field becomes a FAIL line, never a crash."""
    try:
        lines = check(doc)
    except (KeyError, TypeError, ValueError, AttributeError, InvalidOperation, ZeroDivisionError) as error:
        return False, [(False, f"could not run check: {type(error).__name__}: {error}")]
    if not lines:
        return False, [(False, "nothing to check")]
    return all(ok for ok, _ in lines), lines


def validate_file(path):
    """{code: (passed, lines)} for every check on one file."""
    try:
        doc = load_doc(path)
    except (OSError, ValueError) as error:  # JSONDecodeError and UnicodeDecodeError are ValueErrors
        failed = (False, [(False, f"could not load file: {type(error).__name__}: {error}")])
        return {code: failed for code, _, _ in CHECKS}
    return {code: run_check(check, doc) for code, _, check in CHECKS}


def status(passed):
    return "PASS" if passed else "FAIL"


def build_report(folder, results):
    codes = [code for code, _, _ in CHECKS]
    out = ["# Validation report", "",
           f"Folder: `{folder}`. Documents: {len(results)}. Tolerance ±0.01 (a difference of exactly "
           "0.01 passes). Difference = printed − expected. Numbers are shown to at most 4 decimal "
           "places; PASS/FAIL is decided on unrounded values.", "",
           "## Summary", "",
           "| Document | " + " | ".join(c if c != "X1" else "X1 (extra)" for c in codes) + " |",
           "|---" * (len(codes) + 1) + "|"]
    for name, checks in results.items():
        out.append(f"| {name} | " + " | ".join(status(checks[c][0]) for c in codes) + " |")
    out += ["", "## Checks", ""]
    out += [f"- **{code}** {title}" for code, title, _ in CHECKS]
    out += ["", "## Note on V2", "",
            "When a layout prints only a total net and no net per VAT rate, the extractor derives "
            "`net_by_vat_rate` from the line totals. V2 then compares the line totals with their own "
            "sum and proves little. For those documents X1 (per-rate nets add up to the printed "
            "`net_total`, per-rate VAT adds up to the printed `vat_total`) is the useful evidence.", ""]
    for name, checks in results.items():
        out += [f"## {name}", ""]
        for code, title, _ in CHECKS:
            passed, lines = checks[code]
            out.append(f"### {code} {status(passed)}: {title}")
            out += [f"- {status(ok)} {message}" for ok, message in lines]
            out.append("")
    return "\n".join(out)


def main(argv):
    if len(argv) != 2:
        print("usage: python validate.py <outputs-dir>", file=sys.stderr)
        return 2
    folder = Path(argv[1])
    if not folder.is_dir():
        print(f"not a folder: {folder}", file=sys.stderr)
        return 2
    results = {path.name: validate_file(path) for path in sorted(folder.glob("*.json"))}
    report = folder / REPORT_NAME
    report.write_text(build_report(folder, results), encoding="utf-8")
    fails = sum(not passed for checks in results.values() for passed, _ in checks.values())
    print(f"Wrote {report}: {len(results)} documents, {fails} failing checks")
    return 0  # a FAIL is a finding about the documents, not an error of the run


if __name__ == "__main__":
    sys.exit(main(sys.argv))
