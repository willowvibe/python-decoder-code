from shop.cart import Cart
from shop.prices import with_tax


def test_total_adds_default_tax():
    assert Cart({"pen": 1000}, [("pen", 2)]).total() == 2360


def test_with_tax_uses_the_given_rate():
    assert with_tax(1000, 5) == 1050
