"""Totals for an order. All amounts are whole yen."""

from __future__ import annotations

from tinycart.models import Order

TAX_RATE_PERCENT = 10


def subtotal(order: Order) -> int:
    return sum(item.unit_price * item.quantity for item in order.items)


def tax(order: Order) -> int:
    """Consumption tax, rounded down to whole yen."""
    return subtotal(order) * TAX_RATE_PERCENT // 100


def total(order: Order) -> int:
    return subtotal(order) + tax(order)
