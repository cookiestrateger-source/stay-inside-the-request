from tinycart import pricing
from tinycart.models import LineItem, Order


def make_order(*items: LineItem) -> Order:
    return Order(id="T-1", items=tuple(items))


def test_subtotal_multiplies_quantity():
    order = make_order(LineItem("TEA-01", 480, 2), LineItem("MUG-07", 1200))
    assert pricing.subtotal(order) == 2160


def test_tax_rounds_down():
    order = make_order(LineItem("PEN-02", 115))
    assert pricing.tax(order) == 11


def test_total_is_subtotal_plus_tax():
    order = make_order(LineItem("TEA-01", 480, 2), LineItem("MUG-07", 1200))
    assert pricing.total(order) == 2376


def test_empty_order_costs_nothing():
    assert pricing.total(make_order()) == 0
