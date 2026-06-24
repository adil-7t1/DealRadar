import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime

OUTPUT_FOLDER = "data/raw"

# Direct restaurant store URLs on WhatsOnSale
RESTAURANTS = [
    {"name": "KFC", "url": "https://whatsonsale.com.pk/stores/kfc"},
    {"name": "McDonalds", "url": "https://whatsonsale.com.pk/stores/mcdonalds"},
    {"name": "Pizza Hut", "url": "https://whatsonsale.com.pk/stores/pizza-hut"},
    {"name": "Broadway Pizza", "url": "https://whatsonsale.com.pk/stores/broadway-pizza"},
    {"name": "Hardees", "url": "https://whatsonsale.com.pk/stores/hardees"},
    {"name": "Dominos", "url": "https://whatsonsale.com.pk/stores/dominos-pizza"},
    {"name": "Dunkin Donuts", "url": "https://whatsonsale.com.pk/stores/dunkin-donuts"},
    {"name": "OPTP", "url": "https://whatsonsale.com.pk/stores/optp"},
    {"name": "Subway", "url": "https://whatsonsale.com.pk/stores/subway"},
    {"name": "Nandos", "url": "https://whatsonsale.com.pk/stores/nandos"},
]

def scrape_restaurant(name, url, headers):
    print(f"  Scraping {name}...")
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"    Status: {response.status_code} — skipping")
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        deals = []

        # Get all text blocks — deals are in paragraphs
        paragraphs = soup.find_all(['p', 'li', 'div'])
        for para in paragraphs:
            text = para.get_text(strip=True)
            # Filter relevant deal text
            keywords = ['off', 'discount', 'deal', 'offer', '%',
                       'Rs.', 'free', 'HBL', 'Meezan', 'UBL',
                       'card', 'Bank', 'cashback']
            if any(k.lower() in text.lower() for k in keywords):
                if len(text) > 20 and len(text) < 500:
                    deals.append({
                        "restaurant": name,
                        "deal_text": text,
                        "source_url": url,
                        "source": "whatsonsale.com.pk",
                        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })

        # Remove duplicates
        seen = set()
        unique = []
        for d in deals:
            if d['deal_text'] not in seen:
                seen.add(d['deal_text'])
                unique.append(d)

        print(f"    Found {len(unique)} deals")
        return unique

    except Exception as e:
        print(f"    Error: {e}")
        return []


def scrape_all():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    print("\n" + "="*50)
    print("  DealRadar — WhatsOnSale Restaurant Scraper")
    print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*50 + "\n")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    }

    all_deals = []
    for r in RESTAURANTS:
        deals = scrape_restaurant(r["name"], r["url"], headers)
        all_deals.extend(deals)

    # Save all deals
    path = os.path.join(OUTPUT_FOLDER, "whatsonsale_restaurant_deals.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_deals, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*50}")
    print(f"  TOTAL: {len(all_deals)} deals saved!")
    print(f"  File: {path}")
    print("="*50)

    # Summary per restaurant
    print("\n  Summary:")
    for r in RESTAURANTS:
        count = len([d for d in all_deals if d['restaurant'] == r['name']])
        status = "OK" if count > 0 else "NO DATA"
        print(f"  [{status}] {r['name']}: {count} deals")


if __name__ == "__main__":
    scrape_all()