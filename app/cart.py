"""Shopping cart domain logic."""

from dataclasses import dataclass, field


@dataclass
class LineItem:
    sku: str
    name: str
    unit_price_cents: int
    quantity: int = 1

    def subtotal_cents(self) -> int:
        return self.unit_price_cents * self.quantity


@dataclass
class Cart:
    items: dict[str, LineItem] = field(default_factory=dict)

    def add(self, item: LineItem) -> None:
        if item.quantity <= 0:
            raise ValueError("quantity must be positive")
        if item.unit_price_cents < 0:
            raise ValueError("price cannot be negative")
        existing = self.items.get(item.sku)
        if existing:
            existing.quantity += item.quantity
        else:
            self.items[item.sku] = item

    def remove(self, sku: str) -> None:
        if sku not in self.items:
            raise KeyError(f"sku not in cart: {sku}")
        del self.items[sku]

    def total_cents(self) -> int:
        return sum(i.subtotal_cents() for i in self.items.values())

    def apply_discount(self, percent: int) -> int:
        """Return the total after an integer percentage discount."""
        if not 0 <= percent <= 100:
            raise ValueError("percent must be between 0 and 100")
        return self.total_cents() * (100 - percent) // 100
