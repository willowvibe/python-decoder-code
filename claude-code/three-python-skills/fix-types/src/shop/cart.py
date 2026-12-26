from typing import List, Tuple
import datetime
from shop.prices import find_price, with_tax, load_prices


class Cart:
    def __init__(self, prices, lines: List[Tuple[str, int]] = []):
        self.prices = prices
        self.lines = lines

    def add(self, sku: str, qty: int = 1):
        self.lines.append((sku, qty))

    def total(self, tax=None) -> int:
        """Total in paise. Unknown skus are skipped, free items (price 0) are kept."""
        total = 0
        for sku, qty in self.lines:
            price = find_price(self.prices, sku)
            total += with_tax(price, tax) * qty
        return total

    def labels(self) -> List[str]:
        out = []
        for sku, qty in self.lines:
            price = find_price(self.prices, sku)
            l = "%s x%d" % (sku, qty)
            if price == 0:
                l += " (free)"
            out.append(l)
        return out
