"""Command line front end: python -m tinycart orders.json [--json]."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tinycart import pricing
from tinycart.models import Order
from tinycart.report import render_receipt


def load_orders(path: Path) -> list[Order]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Order.from_dict(entry) for entry in raw]


def summarize(order: Order) -> dict:
    return {
        "order": order.to_dict(),
        "subtotal": pricing.subtotal(order),
        "tax": pricing.tax(order),
        "total": pricing.total(order),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tinycart")
    parser.add_argument("orders", type=Path, help="JSON file with a list of orders")
    parser.add_argument("--json", action="store_true", help="print totals as JSON")
    args = parser.parse_args(argv)

    orders = load_orders(args.orders)
    if args.json:
        print(json.dumps([summarize(order) for order in orders], indent=2))
    else:
        print("\n\n".join(render_receipt(order) for order in orders))
    return 0
