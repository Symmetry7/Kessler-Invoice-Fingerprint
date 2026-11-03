"""Tests for validate.py.

Every test works on a copy of a real output JSON inside pytest's tmp_path, altered so the
numbers under test are known. Nothing is written to outputs/.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

import validate

OUTPUTS = Path(__file__).resolve().parent.parent / "outputs"


def first_of_type(doc_type):
    """First output file (by name) with this document_type, so no invoice number is hard-coded."""
    for path in sorted(OUTPUTS.glob("*.json")):
        if json.loads(path.read_text(encoding="utf-8"))["document_type"] == doc_type:
            return path
    pytest.skip(f"no {doc_type} JSON in outputs/")


def copy_with(tmp_path, doc_type, change):
    """Copy a real output into tmp_path, apply change(data) to the copy, return the copy's path."""
    source = first_of_type(doc_type)
    data = json.loads(source.read_text(encoding="utf-8"))
    change(data)
    target = tmp_path / source.name
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def run(check, path):
    """(passed, lines) for one check on one JSON file."""
    return validate.run_check(check, validate.load_doc(path))


def line(total, rate=19, qty=2, price=10, pe=1, disc=None, pos=1):
    return {"position": pos, "article_number": "X-1", "description": "test line", "quantity": qty,
            "unit": "Stk", "unit_price": price, "price_unit": pe, "discount_percent": disc,
            "line_total": total, "vat_rate": rate}


def set_items(*items):
    def change(data):
        data["line_items"] = list(items)
    return change


def set_totals(**fields):
    def change(data):
        data["totals"].update(fields)
    return change


# ---------- V1 line totals ----------

@pytest.mark.parametrize("item", [
    line(20),                                                # 2 x 10 / 1
    line(19.25, qty=500, price=3.85, pe=100),                # price per 100 units
    line(451.63, qty=4, price=116.40, disc=3),               # 451.632, diff -0.002
    line(20.01),                                             # diff exactly +0.01 passes
])
def test_v1_passes_on_invoice(tmp_path, item):
    passed, _ = run(validate.check_v1, copy_with(tmp_path, "invoice", set_items(item)))
    assert passed


@pytest.mark.parametrize("item", [line(21), line(20.02), line(-20)])
def test_v1_fails_on_invoice(tmp_path, item):
    passed, _ = run(validate.check_v1, copy_with(tmp_path, "invoice", set_items(item)))
    assert not passed


def test_v1_credit_note_compares_with_negative_sign(tmp_path):
    passed, _ = run(validate.check_v1, copy_with(tmp_path, "credit_note", set_items(line(-20))))
    assert passed
    passed, _ = run(validate.check_v1, copy_with(tmp_path, "credit_note", set_items(line(20))))
    assert not passed


def test_v1_fail_line_names_line_expected_printed_and_signed_difference(tmp_path):
    passed, lines = run(validate.check_v1, copy_with(tmp_path, "invoice", set_items(line(21, pos=7))))
    assert not passed
    message = lines[0][1]
    assert "line 7" in message
    assert "expected 20, printed 21, difference +1" in message


def test_v1_fails_with_no_line_items(tmp_path):
    passed, _ = run(validate.check_v1, copy_with(tmp_path, "invoice", set_items()))
    assert not passed


# ---------- V2 net per VAT rate ----------

TWO_RATES = set_items(line(20, rate=19), line(10, rate=7, qty=1, pos=2))


def two_rates_with(net):
    def change(data):
        TWO_RATES(data)
        data["totals"]["net_by_vat_rate"] = net
    return change


def test_v2_passes_when_sums_match(tmp_path):
    passed, _ = run(validate.check_v2, copy_with(tmp_path, "invoice", two_rates_with({"19": 20, "7": 10})))
    assert passed


@pytest.mark.parametrize("net", [
    {"19": 20, "7": 11},          # wrong value
    {"19": 20},                   # rate 7 only in the lines
    {"19": 20, "7": 10, "0": 5},  # rate 0 only in the totals
])
def test_v2_fails(tmp_path, net):
    passed, _ = run(validate.check_v2, copy_with(tmp_path, "invoice", two_rates_with(net)))
    assert not passed


def test_v2_null_net_map_is_a_fail_not_a_crash(tmp_path):
    passed, lines = run(validate.check_v2, copy_with(tmp_path, "invoice", set_totals(net_by_vat_rate=None)))
    assert not passed
    assert "AttributeError" in lines[0][1] or "TypeError" in lines[0][1]


# ---------- V3 VAT per rate ----------

@pytest.mark.parametrize("net, vat, expected", [
    ({"19": 100}, {"19": 19}, True),
    ({"19": 100}, {"19": 19.01}, True),           # diff exactly +0.01 passes
    ({"19": 100}, {"19": 19.02}, False),
    ({"19": 100}, {"19": 19, "7": 1}, False),     # rate 7 has no net
    ({"19": 100, "7": 10}, {"19": 19}, False),    # rate 7 has no VAT
])
def test_v3(tmp_path, net, vat, expected):
    path = copy_with(tmp_path, "invoice", set_totals(net_by_vat_rate=net, vat_by_vat_rate=vat))
    passed, _ = run(validate.check_v3, path)
    assert passed is expected


# ---------- V4 gross ----------

@pytest.mark.parametrize("gross, expected", [(119, True), (119.01, True), (118.99, True), (119.02, False)])
def test_v4(tmp_path, gross, expected):
    path = copy_with(tmp_path, "invoice", set_totals(net_total=100, vat_total=19, gross_total=gross))
    passed, _ = run(validate.check_v4, path)
    assert passed is expected


# ---------- V5 supplier VAT ID ----------

@pytest.mark.parametrize("vat_id, expected", [
    ("DE123456789", True), ("DE12345678", False), ("DE 123456789", False), ("AT123456789", False),
    ("DE1234567890", False), (None, False),
])
def test_v5(tmp_path, vat_id, expected):
    def change(data):
        data["supplier"]["vat_id"] = vat_id
    passed, _ = run(validate.check_v5, copy_with(tmp_path, "invoice", change))
    assert passed is expected


# ---------- V6 dates ----------

def dates(document_date="2026-10-06", due_date="2026-11-05", service_date="2026-10-02", until="2026-10-16"):
    def change(data):
        data.update(document_date=document_date, due_date=due_date, service_date=service_date)
        data["cash_discount"] = {"percent": 2, "until": until, "amount": 1} if until else None
    return change


@pytest.mark.parametrize("kwargs", [{}, {"due_date": None, "service_date": None, "until": None},
                                    {"due_date": "2026-10-06"}])
def test_v6_passes(tmp_path, kwargs):
    passed, _ = run(validate.check_v6, copy_with(tmp_path, "invoice", dates(**kwargs)))
    assert passed


@pytest.mark.parametrize("kwargs", [
    {"document_date": "2026-02-30"},
    {"service_date": "06.10.2026"},
    {"due_date": "2026-10-05"},          # before document_date
    {"until": "2026-13-01"},
    {"document_date": None},
])
def test_v6_fails(tmp_path, kwargs):
    passed, _ = run(validate.check_v6, copy_with(tmp_path, "invoice", dates(**kwargs)))
    assert not passed


# ---------- V7 signs ----------

def signed_doc(sign, line_total=None, gross=None, cash_amount=None):
    def change(data):
        data["line_items"] = [line(sign * 20 if line_total is None else line_total)]
        data["totals"] = {"net_by_vat_rate": {"19": sign * 20}, "vat_by_vat_rate": {"19": sign * 3.8},
                          "net_total": sign * 20, "vat_total": sign * 3.8,
                          "gross_total": sign * 23.8 if gross is None else gross}
        if cash_amount is not None:
            data["cash_discount"] = {"percent": 2, "until": "2026-10-16", "amount": cash_amount}
    return change


@pytest.mark.parametrize("doc_type, change, expected", [
    ("invoice", signed_doc(1), True),
    ("invoice", signed_doc(1, line_total=-20), False),
    ("invoice", signed_doc(1, gross=0), False),                   # zero is neither sign
    ("invoice", signed_doc(1, cash_amount=-1), True),             # cash_discount.amount is excluded
    ("credit_note", signed_doc(-1), True),
    ("credit_note", signed_doc(-1, gross=23.8), False),
    ("credit_note", signed_doc(-1, line_total=0), False),
])
def test_v7(tmp_path, doc_type, change, expected):
    passed, _ = run(validate.check_v7, copy_with(tmp_path, doc_type, change))
    assert passed is expected


# ---------- X1 extra check ----------

@pytest.mark.parametrize("net_total, vat_total, expected", [(30, 4.5, True), (31, 4.5, False), (30, 4.6, False)])
def test_x1(tmp_path, net_total, vat_total, expected):
    path = copy_with(tmp_path, "invoice", set_totals(
        net_by_vat_rate={"19": 20, "7": 10}, vat_by_vat_rate={"19": 3.8, "7": 0.7},
        net_total=net_total, vat_total=vat_total))
    passed, _ = run(validate.check_x1, path)
    assert passed is expected


# ---------- loading, formatting, whole run ----------

def test_numbers_load_as_decimal(tmp_path):
    doc = validate.load_doc(copy_with(tmp_path, "invoice", set_totals(net_total=0.1)))
    assert doc["totals"]["net_total"] == Decimal("0.1")


def test_format_at_most_four_decimals_and_signed_difference():
    assert validate.fmt(Decimal("0.047571428")) == "0.0476"
    assert validate.fmt(Decimal("1248.52")) == "1248.52"
    assert validate.fmt_diff(Decimal("36.00")) == "+36.00"
    assert validate.fmt_diff(Decimal("-0.002")) == "-0.002"


def test_main_writes_report_without_crashing_or_touching_json(tmp_path):
    good = copy_with(tmp_path, "invoice", lambda data: None)
    bad = copy_with(tmp_path, "credit_note", set_totals(gross_total=999, net_by_vat_rate=None))
    broken = tmp_path / "zz_broken.json"
    broken.write_text("{not json", encoding="utf-8")
    before = {p.name: p.read_bytes() for p in tmp_path.glob("*.json")}

    assert validate.main(["validate.py", str(tmp_path)]) == 0

    report = (tmp_path / "validation_report.md").read_text(encoding="utf-8")
    assert {p.name: p.read_bytes() for p in tmp_path.glob("*.json")} == before
    summary = [row for row in report.splitlines() if row.startswith("| ") and ".json" in row]
    assert [row.split("|")[1].strip() for row in summary] == sorted([good.name, bad.name, broken.name])
    bad_row = next(row for row in summary if bad.name in row)
    assert "FAIL" in bad_row
    assert next(row for row in summary if broken.name in row).count("FAIL") == len(validate.CHECKS)
    assert "not part of V1" in report
