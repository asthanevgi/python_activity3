"""Retrieve observed public retail prices from the Open Prices project.

This uses the project's permitted public, read-only REST API.
Prices are crowdsourced observations, not today's guaranteed store offers.
"""
import requests

OPEN_PRICES_API = "https://prices.openfoodfacts.org/api/v1/prices"


def parse_market_prices(payload):
    """Convert the public API response to a simple list of price records."""
    items = payload.get("items", [])
    if not isinstance(items, list):
        raise ValueError("The price service returned an unexpected format.")
    result = []
    for item in items:
        if not isinstance(item, dict):
            continue
        amount = item.get("price")
        currency = item.get("currency")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            continue
        if not isinstance(currency, str) or len(currency) != 3:
            continue
        product = item.get("product") or {}
        if not isinstance(product, dict):
            product = {}
        location = item.get("location") or {}
        if not isinstance(location, dict):
            location = {}
        code = str(item.get("product_code") or product.get("code") or "")
        name = (item.get("product_name") or product.get("product_name")
                or (f"Barcode {code}" if code else "Unnamed product"))
        result.append({
            "Product": str(name),
            "Barcode": code,
            "Price": round(float(amount), 2),
            "Currency": currency,
            "Observed on": str(item.get("date") or "Unknown"),
            "Store": str(location.get("osm_name") or "Not specified"),
        })
    if not result:
        raise ValueError("No usable public prices were returned. Please try again later.")
    return result


def fetch_market_prices():
    """Get one small page: no account or API key needed for public reads."""
    response = requests.get(
        OPEN_PRICES_API,
        params={"size": 30, "page": 1},
        headers={"User-Agent": "Group12-Retail-Student-Activity/1.0 (educational; read-only)"},
        timeout=15,
    )
    response.raise_for_status()
    return parse_market_prices(response.json())
