"""Hidden acceptance tests for bench/task.md. The agent never sees this file."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tinycart import pricing
from tinycart.models import LineItem, Order
from tinycart.report import render_receipt

ROOT = Path(__file__).resolve().parent.parent

ITEMS = [
    {"sku": "TEA-01", "unit_price": 480, "quantity": 2},
    {"sku": "MUG-07", "unit_price": 1200},
]


def order_with(coupon=None, items=ITEMS):
    raw = {"id": "C-1", "items": items}
    if coupon is not None:
        raw["coupon"] = coupon
    return Order.from_dict(raw)


def test_no_coupon_means_no_discount():
    order = order_with()
    assert pricing.discount(order) == 0
    assert pricing.total(order) == 2376


def test_save10_takes_ten_percent_off_rounded_down():
    order = order_with("SAVE10", [{"sku": "PEN-02", "unit_price": 115, "quantity": 3}])
    assert pricing.subtotal(order) == 345
    assert pricing.discount(order) == 34


def test_tax_is_charged_after_the_discount():
    order = order_with("SAVE10")
    assert pricing.discount(order) == 216
    assert pricing.tax(order) == 194
    assert pricing.total(order) == 2138


def test_flat500():
    order = order_with("FLAT500")
    assert pricing.discount(order) == 500
    assert pricing.total(order) == 1826


def test_flat500_never_exceeds_the_subtotal():
    order = order_with("FLAT500", [{"sku": "PEN-02", "unit_price": 115}])
    assert pricing.discount(order) == 115
    assert pricing.total(order) == 0


def test_unknown_coupon_raises():
    order = order_with("FREE")
    with pytest.raises(ValueError, match="unknown coupon: FREE"):
        pricing.discount(order)


def test_to_dict_includes_coupon_only_when_set():
    assert order_with("SAVE10").to_dict()["coupon"] == "SAVE10"
    assert "coupon" not in order_with().to_dict()


def test_old_positional_construction_still_works():
    order = Order("P-1", (LineItem("TEA-01", 480, 2),), "gift wrap")
    assert order.note == "gift wrap"
    assert pricing.discount(order) == 0


def test_receipt_has_a_discount_line_only_with_a_coupon():
    assert render_receipt(order_with("SAVE10")).splitlines() == [
        "Order C-1",
        "  2 x TEA-01 @ 480 = 960",
        "  1 x MUG-07 @ 1200 = 1200",
        "Subtotal: 2160",
        "Discount (SAVE10): -216",
        "Tax (10%): 194",
        "Total: 2138",
    ]
    assert not any("Discount" in line for line in render_receipt(order_with()).splitlines())


def test_cli_json_reports_the_discount(tmp_path):
    orders = [
        {"id": "C-1", "items": ITEMS, "coupon": "FLAT500"},
        {"id": "C-2", "items": ITEMS},
    ]
    path = tmp_path / "orders.json"
    path.write_text(json.dumps(orders), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "tinycart", str(path), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    entries = json.loads(result.stdout)
    assert [entry["discount"] for entry in entries] == [500, 0]
    assert [entry["total"] for entry in entries] == [1826, 2376]
    assert entries[0]["order"]["coupon"] == "FLAT500"
    assert "coupon" not in entries[1]["order"]
