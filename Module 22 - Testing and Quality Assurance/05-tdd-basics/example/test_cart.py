import pytest
from cart import ShoppingCart


def test_new_cart_is_empty():
    cart = ShoppingCart()
    assert cart.total() == 0


def test_add_item_increases_total():
    cart = ShoppingCart()
    cart.add("apple", price=1.50, quantity=2)
    assert cart.total() == 3.00


def test_add_multiple_items():
    cart = ShoppingCart()
    cart.add("apple", price=1.50)
    cart.add("banana", price=0.75)
    assert cart.total() == 2.25


def test_quantity_defaults_to_one():
    cart = ShoppingCart()
    cart.add("widget", price=5.00)
    assert cart.item_count() == 1


def test_apply_discount():
    cart = ShoppingCart()
    cart.add("book", price=20.00)
    cart.apply_discount(10)
    assert cart.total() == 18.00


def test_discount_zero_by_default():
    cart = ShoppingCart()
    cart.add("item", price=10.00)
    assert cart.total() == 10.00


def test_invalid_discount_raises():
    cart = ShoppingCart()
    with pytest.raises(ValueError):
        cart.apply_discount(150)


def test_item_count_with_quantities():
    cart = ShoppingCart()
    cart.add("pen", price=1.00, quantity=3)
    cart.add("notebook", price=5.00, quantity=2)
    assert cart.item_count() == 5
