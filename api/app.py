"""
app.py - DealRadar Flask API (pg8000 version)
"""

from flask import Flask, jsonify, request
import pg8000.native
import os
from urllib.parse import urlparse

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_conn():
    p = urlparse(DATABASE_URL)
    return pg8000.native.Connection(
        host=p.hostname,
        port=p.port or 5432,
        database=p.path.lstrip('/'),
        user=p.username,
        password=p.password,
        ssl_context=True
    )

def rows_to_dict(conn, query, params=None):
    if params:
        result = conn.run(query, *params)
    else:
        result = conn.run(query)
    cols = [c['name'] for c in conn.columns]
    return [dict(zip(cols, row)) for row in result]

@app.route("/")
def index():
    return jsonify({
        "project": "DealRadar",
        "version": "1.0",
        "status": "live",
        "endpoints": ["/api/deals", "/api/best-deals", "/api/metrics", "/api/restaurants", "/api/banks"]
    })

@app.route("/api/deals")
def get_deals():
    city = request.args.get("city")
    bank = request.args.get("bank")
    restaurant = request.args.get("restaurant")
    limit = int(request.args.get("limit", 100))

    query = "SELECT * FROM deals WHERE 1=1"
    params = []

    if city:
        query += f" AND LOWER(cities) LIKE '%{city.lower()}%'"
    if bank:
        query += f" AND LOWER(bank) LIKE '%{bank.lower()}%'"
    if restaurant:
        query += f" AND LOWER(restaurant_name_clean) LIKE '%{restaurant.lower()}%'"

    query += f" ORDER BY discount_pct DESC NULLS LAST LIMIT {limit}"

    conn = get_conn()
    rows = rows_to_dict(conn, query)
    conn.close()
    return jsonify({"count": len(rows), "deals": rows})

@app.route("/api/best-deals")
def best_deals():
    city = request.args.get("city")
    bank = request.args.get("bank")
    card_type = request.args.get("card_type")
    limit = int(request.args.get("limit", 20))

    query = """SELECT restaurant_name_clean, bank, card, card_type, discount_pct,
               cities, valid_days, order_type, offer_details, source
               FROM deals WHERE discount_pct IS NOT NULL"""

    if city:
        query += f" AND LOWER(cities) LIKE '%{city.lower()}%'"
    if bank:
        query += f" AND LOWER(bank) LIKE '%{bank.lower()}%'"
    if card_type:
        query += f" AND LOWER(card_type) LIKE '%{card_type.lower()}%'"

    query += f" ORDER BY discount_pct DESC LIMIT {limit}"

    conn = get_conn()
    rows = rows_to_dict(conn, query)
    conn.close()
    return jsonify({"count": len(rows), "best_deals": rows})

@app.route("/api/metrics")
def metrics():
    conn = get_conn()

    total = rows_to_dict(conn, "SELECT COUNT(*) as total FROM deals")[0]["total"]
    restaurants = rows_to_dict(conn, "SELECT COUNT(DISTINCT restaurant_name_clean) as total FROM deals")[0]["total"]
    banks = rows_to_dict(conn, "SELECT COUNT(DISTINCT bank) as total FROM deals WHERE bank != ''")[0]["total"]
    avg_discount = rows_to_dict(conn, "SELECT ROUND(AVG(discount_pct)::numeric, 1) as avg FROM deals WHERE discount_pct IS NOT NULL")[0]["avg"]
    max_discount = rows_to_dict(conn, "SELECT MAX(discount_pct) as max FROM deals WHERE discount_pct IS NOT NULL")[0]["max"]
    sources = rows_to_dict(conn, "SELECT source, COUNT(*) as count FROM deals GROUP BY source")

    conn.close()
    return jsonify({
        "total_deals": total,
        "total_restaurants": restaurants,
        "total_banks": banks,
        "avg_discount_pct": float(avg_discount or 0),
        "max_discount_pct": max_discount,
        "by_source": {r["source"]: r["count"] for r in sources}
    })

@app.route("/api/restaurants")
def restaurants():
    conn = get_conn()
    rows = rows_to_dict(conn, """
        SELECT restaurant_name_clean, COUNT(*) as deal_count,
               MAX(discount_pct) as best_discount
        FROM deals WHERE restaurant_name_clean != ''
        GROUP BY restaurant_name_clean
        ORDER BY deal_count DESC LIMIT 100
    """)
    conn.close()
    return jsonify({"restaurants": rows})

@app.route("/api/banks")
def banks():
    conn = get_conn()
    rows = rows_to_dict(conn, """
        SELECT bank, COUNT(*) as deal_count,
               ROUND(AVG(discount_pct)::numeric, 1) as avg_discount
        FROM deals WHERE bank != '' AND bank IS NOT NULL
        GROUP BY bank ORDER BY deal_count DESC
    """)
    conn.close()
    return jsonify({"banks": rows})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
