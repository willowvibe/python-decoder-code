import os, json
from typing import Optional, List, Dict

DEFAULT_TAX = 18


def load_prices(path):
    """Read {sku: price in paise} from a JSON file. A missing file means no prices."""
    try:
        with open(path) as f:
            return json.load(f)
    except:
        return {}


def find_price(prices: Dict[str, int], sku: str) -> int:
    """Price in paise, or None when the sku is unknown."""
    return prices.get(sku)


def with_tax(paise: int, percent: int = None) -> int:
    """Add tax. 0 is a real rate (books), so only None means the default."""
    if percent == None:
        percent = DEFAULT_TAX
    return round(paise * (100 + percent) / 100)
