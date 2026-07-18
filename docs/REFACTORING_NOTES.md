# Refactoring Notes — `app/inventory.py`

## Why this module

`InventoryManager` was the classic legacy shape: one `do_op(op, sku, qty, loc)`
God-method dispatching on string op codes, five levels of nested `if`s,
duplicated add/accumulate logic for the default vs. named locations, and a
single-letter `self.d` for its core data structure. Every new operation would
have grown the same method further.

## Safety net first

`tests/test_inventory.py` (10 behavioral tests) was written against the legacy
implementation *before* touching it, pinning: per-location vs. total counts,
missing-sku/missing-location behavior, the `False`-not-exception contract on
failed removes, audit-log entries recording the *passed* (not resolved)
location, and `locations()` listing only positive stock.

## What changed

- String dispatch → four named methods (`add`, `remove`, `count`, `locations`);
  `do_op` kept as a thin shim so legacy callers keep working.
- Nested location handling → a single `DEFAULT_LOCATION` resolution point and
  `dict.setdefault`/`get` instead of repeated key-existence ladders.
- `self.d` → `self._stock` with type annotations.

## Behavior preserved — including a subtle edge

First draft of `remove()` computed `available = stock.get(sku, {}).get(loc, 0)`
and compared `available < qty`. For `qty=0` on a **missing** sku/location the
legacy code returned `False` (key-existence checked first), while the draft
would have proceeded and crashed/created state. Caught during review, fixed by
checking key existence before comparing quantities. This is exactly the class
of regression the pinned tests + review discipline exist for.

## Result

All 46 tests green before and after (`pytest tests/ bot_tests/`), diff is
behavior-neutral, and the module went from 84 lines of nesting to a flat,
documented class.
