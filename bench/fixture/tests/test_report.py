from tinycart.models import LineItem, Order
from tinycart.report import render_receipt


def test_receipt_lists_items_and_totals():
    order = Order(
        id="A-1001",
        items=(LineItem("TEA-01", 480, 2), LineItem("MUG-07", 1200)),
        note="gift wrap",
    )
    assert render_receipt(order).splitlines() == [
        "Order A-1001",
        "  2 x TEA-01 @ 480 = 960",
        "  1 x MUG-07 @ 1200 = 1200",
        "Subtotal: 2160",
        "Tax (10%): 216",
        "Total: 2376",
        "Note: gift wrap",
    ]
