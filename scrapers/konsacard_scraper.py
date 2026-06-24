"""
konsacard_scraper.py - DealRadar Project
Scrapes restaurant bank card deals from konsacard.pk
1,237 restaurants, 19 banks, 3 cities

Usage: python konsacard_scraper.py
Output: data/raw/konsacard_deals.json
"""

import requests
from bs4 import BeautifulSoup
import json
import os
import time
from datetime import datetime

OUTPUT_FOLDER = "data/raw"
BASE_URL = "https://konsacard.pk"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}

# Target restaurants — add more as needed
TARGET_RESTAURANTS = [
    "kfc", "mcdonalds", "pizza-hut", "broadway-pizza",
    "hardees", "dominos-pizza", "subway", "nandos",
    "optp", "dunkin-donuts", "burger-king", "tim-hortons",
    "carl-s-jr", "salt-n-pepper", "burning-brownie",
]


def get_all_restaurant_slugs():
    """Get all restaurant slugs from the directory page."""
    print("  Fetching restaurant directory...")
    resp = requests.get(f"{BASE_URL}/restaurants/", headers=HEADERS, timeout=20)
    soup = BeautifulSoup(resp.content, 'html.parser')

    slugs = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        if '/restaurants/' in href and href != '/restaurants/':
            slug = href.strip('/').split('/')[-1]
            if slug and slug != 'restaurants':
                slugs.append(slug)

    # Remove duplicates
    slugs = list(dict.fromkeys(slugs))
    print(f"  Found {len(slugs)} restaurants in directory")
    return slugs


def scrape_restaurant_page(slug):
    """Scrape one restaurant page for all bank deals."""
    url = f"{BASE_URL}/restaurants/{slug}/"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return []

        soup = BeautifulSoup(resp.content, 'html.parser')

        # Get restaurant name
        h1 = soup.find('h1')
        restaurant_name = h1.get_text(strip=True) if h1 else slug

        # Get cities from meta description
        meta_desc = soup.find('meta', {'name': 'description'})
        cities_text = ""
        if meta_desc:
            content = meta_desc.get('content', '')
            if 'in ' in content:
                cities_text = content.split('in ')[-1].split('.')[0].strip()

        # Get best discount from meta
        best_discount = None
        if meta_desc:
            content = meta_desc.get('content', '')
            import re
            match = re.search(r'Up to (\d+)%', content)
            if match:
                best_discount = int(match.group(1))

        deals = []

        # Parse table rows
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:]  # skip header
            for row in rows:
                cols = row.find_all(['td', 'th'])
                if len(cols) >= 6:
                    try:
                        bank = cols[0].get_text(strip=True)
                        card = cols[1].get_text(strip=True)
                        card_type = cols[2].get_text(strip=True)
                        offer = cols[3].get_text(strip=True)
                        discount = cols[4].get_text(strip=True)
                        cap = cols[5].get_text(strip=True)
                        days = cols[6].get_text(strip=True) if len(cols) > 6 else "All Days"
                        order = cols[7].get_text(strip=True) if len(cols) > 7 else "N/A"

                        # Extract discount percentage
                        import re
                        pct = None
                        pct_match = re.search(r'(\d+)%', discount)
                        if pct_match:
                            pct = int(pct_match.group(1))
                        # Also check Rs. savings
                        rs_match = re.search(r'Save Rs\.\s*([\d,]+)', discount)
                        savings_pkr = None
                        if rs_match:
                            savings_pkr = int(rs_match.group(1).replace(',', ''))

                        if bank and card:
                            deals.append({
                                "restaurant_name": restaurant_name,
                                "restaurant_slug": slug,
                                "bank": bank,
                                "card": card,
                                "card_type": card_type,
                                "offer_details": offer[:200],
                                "discount_text": discount,
                                "discount_pct": pct,
                                "savings_pkr": savings_pkr,
                                "cap": cap,
                                "valid_days": days,
                                "order_type": order,
                                "cities": cities_text,
                                "source_url": url,
                                "source": "konsacard.pk",
                                "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            })
                    except Exception:
                        continue

        return deals

    except Exception as e:
        return []


def scrape_all():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    print("\n" + "="*55)
    print("  DealRadar — KonsaCard Scraper")
    print(f"  Target: 1,237 restaurants, 19 banks, 3 cities")
    print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*55 + "\n")

    # Get all restaurant slugs
    all_slugs = get_all_restaurant_slugs()

    all_deals = []
    total = len(all_slugs)

    print(f"\n  Scraping {total} restaurant pages...")
    print("  (This will take ~10-15 minutes for all restaurants)")
    print("  (Ctrl+C to stop early — partial data will be saved)\n")

    for i, slug in enumerate(all_slugs):
        try:
            deals = scrape_restaurant_page(slug)
            if deals:
                all_deals.extend(deals)
                print(f"  [{i+1}/{total}] {deals[0]['restaurant_name']}: {len(deals)} deals")
            else:
                print(f"  [{i+1}/{total}] {slug}: no deals")

            # Polite delay
            time.sleep(0.5)

            # Save progress every 100 restaurants
            if (i + 1) % 100 == 0:
                path = os.path.join(OUTPUT_FOLDER, "konsacard_deals.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(all_deals, f, indent=2, ensure_ascii=False)
                print(f"\n  Progress saved: {len(all_deals)} deals so far\n")

        except KeyboardInterrupt:
            print("\n  Stopped by user — saving partial data...")
            break
        except Exception as e:
            continue

    # Final save
    path = os.path.join(OUTPUT_FOLDER, "konsacard_deals.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_deals, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*55}")
    print(f"  DONE — {len(all_deals)} deals saved!")
    print(f"  File: {path}")
    print("="*55)

    # Summary
    banks = {}
    for d in all_deals:
        banks[d['bank']] = banks.get(d['bank'], 0) + 1

    print("\n  Top banks by deals:")
    for bank, count in sorted(banks.items(), key=lambda x: -x[1])[:10]:
        print(f"  {bank}: {count}")


if __name__ == "__main__":
    scrape_all()