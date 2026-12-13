import pytest

from tinycart.models import LineItem, Order


def test_order_round_trip():
    raw = {
        "id": "A-1",
        "items": [{"sku": "TEA-01", "unit_price": 480, "quantity": 2}],
        "note": "gift wrap",
    }
    assert Order.from_dict(raw).to_dict() == raw


def test_quantity_defaults_to_one():
    item = LineItem.from_dict({"sku": "MUG-07", "unit_price": 1200})
    assert item.quantity == 1


def test_note_is_left_out_when_empty():
    order = Order.from_dict({"id": "A-2", "items": []})
    assert "note" not in order.to_dict()


def test_unknown_order_key_is_rejected():
    with pytest.raises(ValueError):
        Order.from_dict({"id": "A-3", "items": [], "colour": "red"})


def test_negative_price_is_rejected():
    with pytest.raises(ValueError):
        LineItem.from_dict({"sku": "X", "unit_price": -1})
