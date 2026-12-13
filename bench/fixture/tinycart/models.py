"""Order data model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LineItem:
    sku: str
    unit_price: int
    quantity: int = 1

    @classmethod
    def from_dict(cls, raw: dict) -> LineItem:
        unknown = set(raw) - {"sku", "unit_price", "quantity"}
        if unknown:
            raise ValueError(f"unexpected item keys: {sorted(unknown)}")
        item = cls(
            sku=raw["sku"],
            unit_price=raw["unit_price"],
            quantity=raw.get("quantity", 1),
        )
        if item.unit_price < 0 or item.quantity < 1:
            raise ValueError(f"invalid item: {item.sku}")
        return item

    def to_dict(self) -> dict:
        return {
            "sku": self.sku,
            "unit_price": self.unit_price,
            "quantity": self.quantity,
        }


@dataclass(frozen=True)
class Order:
    id: str
    items: tuple[LineItem, ...]
    note: str = ""

    @classmethod
    def from_dict(cls, raw: dict) -> Order:
        unknown = set(raw) - {"id", "items", "note"}
        if unknown:
            raise ValueError(f"unexpected order keys: {sorted(unknown)}")
        return cls(
            id=raw["id"],
            items=tuple(LineItem.from_dict(item) for item in raw["items"]),
            note=raw.get("note", ""),
        )

    def to_dict(self) -> dict:
        data: dict = {
            "id": self.id,
            "items": [item.to_dict() for item in self.items],
        }
        if self.note:
            data["note"] = self.note
        return data
