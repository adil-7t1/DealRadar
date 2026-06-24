"""
propakistani_scraper_v2.py - DealRadar Project
Improved scraper - properly parses restaurant name + discount %
"""

import requests
from bs4 import BeautifulSoup
import json
import os
import time
import re
from datetime import datetime

OUTPUT_FOLDER = "data/raw"

SOURCES = [
    {"city": "Lahore",     "bank": "HBL",               "url": "https://propakistani.pk/tools/cards/discounts/lahore/hbl/"},
    {"city": "Lahore",     "bank": "UBL",               "url": "https://propakistani.pk/tools/cards/discounts/lahore/ubl-bank/"},
    {"city": "Lahore",     "bank": "Standard Chartered", "url": "https://propakistani.pk/tools/cards/discounts/lahore/sc/"},
    {"city": "Lahore",     "bank": "Meezan Bank",        "url": "https://propakistani.pk/tools/cards/discounts/lahore/meezan-bank/"},
    {"city": "Lahore",     "bank": "Faysal Bank",        "url": "https://propakistani.pk/tools/cards/discounts/lahore/faysal-bank/"},
    {"city": "Karachi",    "bank": "HBL",               "url": "https://propakistani.pk/tools/cards/discounts/karachi/hbl/"},
    {"city": "Karachi",    "bank": "UBL",               "url": "https://propakistani.pk/tools/cards/discounts/karachi/ubl-bank/"},
    {"city": "Karachi",    "bank": "Standard Chartered", "url": "https://propakistani.pk/tools/cards/discounts/karachi/sc/"},
    {"city": "Karachi",    "bank": "Meezan Bank",        "url": "https://propakistani.pk/tools/cards/discounts/karachi/meezan-bank/"},
    {"city": "Islamabad",  "bank": "HBL",               "url": "https://propakistani.pk/tools/cards/discounts/islamabad/hbl/"},
    {"city": "Islamabad",  "bank": "UBL",               "url": "https://propakistani.pk/tools/cards/discounts/islamabad/ubl-bank/"},
    {"city": "Islamabad",  "bank": "Meezan Bank",        "url": "https://propakistani.pk/tools/cards/discounts/islamabad/meezan-bank/"},
    {"city": "Faisalabad", "bank": "HBL",               "url": "https://propakistani.pk/tools/cards/discounts/faisalabad/hbl/"},
    {"city": "Faisalabad", "bank": "UBL",               "url": "https://propakistani.pk/tools/cards/discounts/faisalabad/ubl-bank/"},
]

# Food/restaurant keywords
FOOD_KEYWORDS = [
    'restaurant', 'cafe', 'food', 'burger', 'pizza', 'grill', 'kitchen',
    'bakery', 'lounge', 'dining', 'bbq', 'biryani', 'steak', 'sushi',
    'chinese', 'bar.b.q', 'salt n pepper', 'kolachi', 'burning brownie',
    'kfc', 'mcdonald', 'hardee', 'domino', 'subway', 'nando', 'optp',
    'dunkin', 'broadway', 'tim horton', 'carl', 'espresso', 'coffee',
    'inn', 'hotel', 'avari', 'pc ', 'marriott', 'buffet', 'barbeque',
    'tikka', 'karahi', 'desi', 'continental', 'thai', 'japanese',
    'cinnabon', 'gloria jeans', 'second cup', 'cinnamon', 'fuchsia',
    'fujiyama', 'galito', 'ginsoy', 'dynasty', 'bistro', 'citrus',
    'pantry', 'monal', 'tuscany', 'jade', 'chaaye', 'kababjees'
]

def is_restaurant(name):
    name_lower = name.lower()
    return any(kw in name_lower for kw in FOOD_KEYWORDS)

def scrape_source(city, bank, url, headers):
    print(f"  Scraping {city} — {bank}...")
    try:
        time.sleep(2)
        r = requests.get(url, headers=headers, timeout=20)
        if r.status_code != 200:
            print(f"    Status: {r.status_code} — skip")
            return []

        soup = BeautifulSoup(r.content, 'html.parser')
        text = soup.get_text(separator='\n')
        lines = [l.strip() for l in text.split('\n') if l.strip()]

        deals = []
        seen = set()
        i = 0

        while i < len(lines):
            line = lines[i]

            # Pattern: percentage on its own line like "20%"
            pct_match = re.match(r'^(\d+)%$', line)
            if pct_match:
                discount_pct = int(pct_match.group(1))

                # Look back for restaurant name and offer text
                restaurant_name = ""
                offer_text = ""

                if i >= 2:
                    prev2 = lines[i-2]  # Restaurant name
                    prev1 = lines[i-1]  # Offer text

                    # Validate: prev2 should be a name (not navigation/junk)
                    skip_words = ['skip', 'content', 'news', 'mobile', 'careers',
                                  'contact', 'prayer', 'banking', 'debit', 'credit',
                                  'packages', 'prices', 'timings', 'discounts']
                    if not any(sw in prev2.lower() for sw in skip_words) and len(prev2) > 2:
                        restaurant_name = prev2
                        offer_text = prev1

                elif i >= 1:
                    prev1 = lines[i-1]
                    if 'enjoy' in prev1.lower() or 'off' in prev1.lower():
                        offer_text = prev1
                        # Try to extract name from offer text
                        if ' at ' in prev1.lower():
                            restaurant_name = prev1.lower().split(' at ')[-1].split(' with ')[0].strip().title()
                        elif ' on ' in prev1.lower():
                            restaurant_name = prev1.lower().split(' on ')[-1].split(' with ')[0].strip().title()

                if not restaurant_name:
                    i += 1
                    continue

                # Only keep restaurants
                if not is_restaurant(restaurant_name):
                    i += 1
                    continue

                # Deduplicate
                key = f"{restaurant_name}_{bank}_{city}_{discount_pct}"
                if key in seen:
                    i += 1
                    continue
                seen.add(key)

                deals.append({
                    "source": "propakistani",
                    "restaurant_name": restaurant_name,
                    "restaurant_name_clean": restaurant_name,
                    "bank": bank,
                    "card": "Credit/Debit",
                    "card_type": "",
                    "discount_pct": discount_pct,
                    "savings_pkr": None,
                    "cap": "",
                    "valid_days": "All Days",
                    "order_type": "Dine-In",
                    "cities": city,
                    "offer_details": offer_text[:200],
                    "source_url": url,
                    "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "deal_type": "Bank Deal"
                })

            i += 1

        print(f"    Found {len(deals)} restaurant deals")
        return deals

    except Exception as e:
        print(f"    Error: {str(e)[:60]}")
        return []


def scrape_all():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    print("\n" + "="*55)
    print("  DealRadar — ProPakistani Scraper v2")
    print(f"  Cities: Lahore, Karachi, Islamabad, Faisalabad")
    print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*55 + "\n")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    }

    all_deals = []
    for source in SOURCES:
        deals = scrape_source(source["city"], source["bank"], source["url"], headers)
        all_deals.extend(deals)

    # Save JSON
    path = os.path.join(OUTPUT_FOLDER, "propakistani_bank_deals.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_deals, f, indent=2, ensure_ascii=False)

    # Save CSV
    import csv
    csv_path = os.path.join(OUTPUT_FOLDER, "propakistani_bank_deals.csv")
    if all_deals:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=all_deals[0].keys())
            writer.writeheader()
            writer.writerows(all_deals)

    print(f"\n{'='*55}")
    print(f"  TOTAL: {len(all_deals)} restaurant deals saved!")
    print(f"  JSON: {path}")
    print(f"  CSV:  {csv_path}")
    print("="*55)

    # Summary
    print("\n  By City:")
    for city in ["Lahore", "Karachi", "Islamabad", "Faisalabad"]:
        count = len([d for d in all_deals if d['cities'] == city])
        print(f"  {city}: {count}")

    print("\n  By Bank:")
    banks = {}
    for d in all_deals:
        banks[d['bank']] = banks.get(d['bank'], 0) + 1
    for bank, count in sorted(banks.items(), key=lambda x: -x[1]):
        print(f"  {bank}: {count}")

    print("\n  Sample deals:")
    for d in all_deals[:5]:
        print(f"  [{d['cities']}] {d['restaurant_name']} — {d['bank']}: {d['discount_pct']}%")


if __name__ == "__main__":
    scrape_all()
