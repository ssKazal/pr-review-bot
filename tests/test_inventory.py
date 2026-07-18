"""Behavioral tests for the legacy inventory module.

These pin down current behavior so the module can be refactored safely.
"""

import pytest

from app.inventory import InventoryManager


@pytest.fixture
def inv():
    m = InventoryManager()
    m.do_op("add", "SKU1", 10)
    m.do_op("add", "SKU1", 5, "warehouse-b")
    m.do_op("add", "SKU2", 3, "warehouse-a")
    return m


def test_count_total(inv):
    assert inv.do_op("count", "SKU1") == 15


def test_count_per_location(inv):
    assert inv.do_op("count", "SKU1", loc="warehouse-b") == 5
    assert inv.do_op("count", "SKU1", loc="default") == 10


def test_count_missing_is_zero(inv):
    assert inv.do_op("count", "NOPE") == 0
    assert inv.do_op("count", "SKU1", loc="nowhere") == 0


def test_add_accumulates(inv):
    inv.do_op("add", "SKU1", 2)
    assert inv.do_op("count", "SKU1", loc="default") == 12


def test_remove_success(inv):
    assert inv.do_op("remove", "SKU1", 4) is True
    assert inv.do_op("count", "SKU1", loc="default") == 6


def test_remove_insufficient_stock(inv):
    assert inv.do_op("remove", "SKU2", 99, "warehouse-a") is False
    assert inv.do_op("count", "SKU2") == 3


def test_remove_missing_sku(inv):
    assert inv.do_op("remove", "NOPE", 1) is False


def test_locations_lists_only_stocked(inv):
    inv.do_op("remove", "SKU1", 5, "warehouse-b")
    assert inv.do_op("locations", "SKU1") == ["default"]
    assert inv.do_op("locations", "NOPE") == []


def test_bad_op_raises(inv):
    with pytest.raises(ValueError):
        inv.do_op("explode", "SKU1")


def test_audit_log(inv):
    inv.do_op("remove", "SKU2", 1, "warehouse-a")
    assert inv.log[-1] == ("remove", "SKU2", 1, "warehouse-a")
