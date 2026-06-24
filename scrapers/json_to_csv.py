import json
import csv
import os

RAW_FOLDER = "data/raw"
OUTPUT_FOLDER = "data/raw"

KONSACARD_FIELDS = ["source","restaurant_name","bank","card","card_type","discount_pct","savings_pkr","cap","valid_days","order_type","cities","offer_details","source_url","scraped_at"]

def flatten_konsacard():
    path_in = f"{RAW_FOLDER}/konsacard_deals.json"
    if not os.path.exists(path_in):
        print("KonsaCard: JSON not found — skipping")
        return
    with open(path_in, encoding="utf-8") as f:
        data = json.load(f)
    if not data:
        print("KonsaCard: empty JSON — skipping")
        return
    rows = []
    for d in data:
        rows.append({
            "source": "konsacard",
            "restaurant_name": d.get("restaurant_name", ""),
            "bank": d.get("bank", ""),
            "card": d.get("card", ""),
            "card_type": d.get("card_type", ""),
            "discount_pct": d.get("discount_pct", ""),
            "savings_pkr": d.get("savings_pkr", ""),
            "cap": d.get("cap", ""),
            "valid_days": d.get("valid_days", ""),
            "order_type": d.get("order_type", ""),
            "cities": d.get("cities", ""),
            "offer_details": d.get("offer_details", "")[:200],
            "source_url": d.get("source_url", ""),
            "scraped_at": d.get("scraped_at", "")
        })
    path = f"{OUTPUT_FOLDER}/konsacard_deals.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=KONSACARD_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"KonsaCard: {len(rows)} rows saved")

def flatten_propakistani():
    path_in = f"{RAW_FOLDER}/propakistani_bank_deals.json"
    if not os.path.exists(path_in):
        print("ProPakistani: JSON not found — skipping")
        return
    with open(path_in, encoding="utf-8") as f:
        data = json.load(f)
    if not data:
        print("ProPakistani: empty JSON — skipping")
        return
    rows = []
    for d in data:
        rows.append({
            "source": "propakistani",
            "restaurant_name": d.get("restaurant_name", ""),
            "bank": d.get("bank", ""),
            "card": "", "card_type": "",
            "discount_pct": d.get("discount_pct", ""),
            "savings_pkr": "", "cap": "", "valid_days": "", "order_type": "",
            "cities": d.get("city", ""),
            "offer_details": d.get("deal_text", "")[:200],
            "source_url": d.get("source_url", ""),
            "scraped_at": d.get("scraped_at", "")
        })
    path = f"{OUTPUT_FOLDER}/propakistani_bank_deals.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=KONSACARD_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"ProPakistani: {len(rows)} rows saved")

def flatten_whatsonsale():
    path_in = f"{RAW_FOLDER}/whatsonsale_restaurant_deals.json"
    if not os.path.exists(path_in):
        print("WhatsOnSale: JSON not found — skipping")
        return
    with open(path_in, encoding="utf-8") as f:
        data = json.load(f)
    if not data:
        print("WhatsOnSale: empty JSON — skipping")
        return
    rows = []
    for d in data:
        rows.append({
            "source": "whatsonsale",
            "restaurant_name": d.get("restaurant", ""),
            "bank": "", "card": "", "card_type": "",
            "discount_pct": "", "savings_pkr": "", "cap": "",
            "valid_days": "", "order_type": "",
            "cities": "Pakistan",
            "offer_details": d.get("deal_text", "")[:200],
            "source_url": d.get("source_url", ""),
            "scraped_at": d.get("scraped_at", "")
        })
    path = f"{OUTPUT_FOLDER}/whatsonsale_restaurant_deals.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=KONSACARD_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"WhatsOnSale: {len(rows)} rows saved")

if __name__ == "__main__":
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    print("Converting JSON to CSV...")
    flatten_konsacard()
    flatten_propakistani()
    flatten_whatsonsale()
    print("\nDone!")
