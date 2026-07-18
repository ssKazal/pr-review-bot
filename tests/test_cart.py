import pytest

from app.cart import Cart, LineItem


def make_cart():
    c = Cart()
    c.add(LineItem("A1", "Widget", 500, 2))
    c.add(LineItem("B2", "Gadget", 1250, 1))
    return c


def test_total():
    assert make_cart().total_cents() == 2250


def test_add_merges_quantity():
    c = make_cart()
    c.add(LineItem("A1", "Widget", 500, 3))
    assert c.items["A1"].quantity == 5


def test_add_rejects_bad_quantity():
    with pytest.raises(ValueError):
        Cart().add(LineItem("X", "Bad", 100, 0))


def test_add_rejects_negative_price():
    with pytest.raises(ValueError):
        Cart().add(LineItem("X", "Bad", -1, 1))


def test_remove():
    c = make_cart()
    c.remove("A1")
    assert c.total_cents() == 1250


def test_remove_missing_raises():
    with pytest.raises(KeyError):
        make_cart().remove("ZZ")


def test_discount():
    assert make_cart().apply_discount(10) == 2025


def test_discount_bounds():
    c = make_cart()
    with pytest.raises(ValueError):
        c.apply_discount(101)
    with pytest.raises(ValueError):
        c.apply_discount(-1)
