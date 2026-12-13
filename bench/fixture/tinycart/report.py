"""Plain-text receipts."""

from __future__ import annotations

from tinycart import pricing
from tinycart.models import Order


def render_receipt(order: Order) -> str:
    lines = [f"Order {order.id}"]
    for item in order.items:
        line_total = item.unit_price * item.quantity
        lines.append(
            f"  {item.quantity} x {item.sku} @ {item.unit_price} = {line_total}"
        )
    lines.append(f"Subtotal: {pricing.subtotal(order)}")
    lines.append(f"Tax ({pricing.TAX_RATE_PERCENT}%): {pricing.tax(order)}")
    lines.append(f"Total: {pricing.total(order)}")
    if order.note:
        lines.append(f"Note: {order.note}")
    return "\n".join(lines)
