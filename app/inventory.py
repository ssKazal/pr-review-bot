"""Inventory management.

Refactored from a single string-dispatched `do_op` method into named methods.
`do_op` remains as a thin compatibility shim for legacy callers; behavior is
pinned by tests/test_inventory.py.
"""

DEFAULT_LOCATION = "default"


class InventoryManager:
    def __init__(self):
        self._stock: dict[str, dict[str, int]] = {}
        self.log: list[tuple] = []

    def add(self, sku: str, qty: int, loc: str | None = None) -> bool:
        location = loc if loc is not None else DEFAULT_LOCATION
        per_location = self._stock.setdefault(sku, {})
        per_location[location] = per_location.get(location, 0) + qty
        self.log.append(("add", sku, qty, loc))
        return True

    def remove(self, sku: str, qty: int, loc: str | None = None) -> bool:
        location = loc if loc is not None else DEFAULT_LOCATION
        per_location = self._stock.get(sku)
        if per_location is None or location not in per_location:
            return False
        if per_location[location] < qty:
            return False
        per_location[location] -= qty
        self.log.append(("remove", sku, qty, loc))
        return True

    def count(self, sku: str, loc: str | None = None) -> int:
        per_location = self._stock.get(sku, {})
        if loc is not None:
            return per_location.get(loc, 0)
        return sum(per_location.values())

    def locations(self, sku: str) -> list[str]:
        return [loc for loc, qty in self._stock.get(sku, {}).items() if qty > 0]

    def do_op(self, op: str, sku: str, qty: int | None = None, loc: str | None = None):
        """Legacy string-dispatch entry point; prefer the named methods."""
        if op == "add":
            return self.add(sku, qty, loc)
        if op == "remove":
            return self.remove(sku, qty, loc)
        if op == "count":
            return self.count(sku, loc)
        if op == "locations":
            return self.locations(sku)
        raise ValueError("bad op: " + str(op))
