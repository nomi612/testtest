"""Mock webhook API listener for an AI agent's drink-ordering tool call.

The agent POSTs one or more product queries (e.g. "sprite", "coke"). The API
returns a JSON order line for every query, populated with mock data for the
EU / Croatian market.
"""

import json
import random

from flask import Flask, jsonify, request

app = Flask(__name__)

# --- Mock data pools (Croatian / EU market) ---------------------------------

PRODUCT_CATALOG = {
    "coke": {"name": "Coca-Cola 0.5 L", "price_eur": 1.49},
    "coca-cola": {"name": "Coca-Cola 0.5 L", "price_eur": 1.49},
    "sprite": {"name": "Sprite 0.5 L", "price_eur": 1.39},
    "fanta": {"name": "Fanta Orange 0.5 L", "price_eur": 1.39},
    "cockta": {"name": "Cockta 0.5 L", "price_eur": 1.29},
    "jamnica": {"name": "Jamnica Sparkling Water 0.5 L", "price_eur": 0.99},
    "jana": {"name": "Jana Still Water 0.5 L", "price_eur": 0.99},
    "pipi": {"name": "Pipi Orange 0.5 L", "price_eur": 1.29},
    "ozujsko": {"name": "Ozujsko Beer 0.5 L", "price_eur": 1.59},
    "karlovacko": {"name": "Karlovacko Beer 0.5 L", "price_eur": 1.59},
    "red bull": {"name": "Red Bull 0.25 L", "price_eur": 2.19},
    "orange juice": {"name": "Cedevita Orange Juice 1 L", "price_eur": 2.49},
}

def build_order_line(query):
    """Return a mock order-line dict for a single product query."""
    key = query.strip().lower()
    product = PRODUCT_CATALOG.get(key)
    quantity = random.randint(1, 24)

    line = {
        "productQuery": query,
        "quantity": quantity,
    }

    if product:
        line["productName"] = product["name"]
        line["unitPriceEur"] = product["price_eur"]
        line["lineTotalEur"] = round(product["price_eur"] * quantity, 2)
        line["available"] = True
    else:
        line["productName"] = None
        line["available"] = False
        line["message"] = f"No product matched query '{query}'."

    return line


def extract_queries(args):
    """Pull a list of query strings out of the request query parameters.

    Supports repeated params (?query=sprite&query=coke) and comma-separated
    values (?query=sprite,coke) under either 'query' or 'queries'.
    """
    raw = args.getlist("query") + args.getlist("queries")
    queries = []
    for value in raw:
        queries.extend(part.strip() for part in value.split(",") if part.strip())
    return queries


@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    queries = extract_queries(request.args)

    if not queries:
        return (
            jsonify(
                {
                    "error": "No product query provided.",
                    "hint": "Pass queries as query params, e.g. "
                    "/webhook?query=sprite&query=coke",
                }
            ),
            400,
        )

    results = [build_order_line(q) for q in queries]
    response = {"count": len(results), "results": results}

    print("--- webhook response ---")
    print(json.dumps(response, indent=2, ensure_ascii=False))

    return jsonify(response)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


