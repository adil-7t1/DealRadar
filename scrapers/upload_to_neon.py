"""
upload_to_neon.py - GitHub Actions use karta hai
Scraped CSV data ko Neon DB mein upload karta hai
"""
import psycopg2
import csv
import os
from datetime import datetime

DATABASE_URL = os.environ.get("DATABASE_URL")

def parse_float(val):
    try:
        return float(val) if val and str(val).strip() != '' else None
    except:
        return None

def parse_date(val):
    try:
        return datetime.strptime(val.strip(), "%Y-%m-%d %H:%M:%S") if val and val.strip() != '' else None
    except:
        return None

def upload():
    print("Connecting to Neon DB...")
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()

    # Log start
    cur.execute("INSERT INTO scrape_logs (source, records_scraped, status) VALUES (%s, %s, %s)",
                ("github_actions", 0, "started"))
    conn.commit()

    # Clear old data
    cur.execute("TRUNCATE TABLE deals RESTART IDENTITY;")
    conn.commit()
    print("Old data cleared.")

    # Read CSV files
    csv_files = [
        "data/raw/konsacard_deals.csv",
        "data/raw/propakistani_bank_deals.csv",
        "data/raw/whatsonsale_restaurant_deals.csv"
    ]

    total = 0
    for csv_file in csv_files:
        if not os.path.exists(csv_file):
            print(f"  Skipping {csv_file} — not found")
            continue

        with open(csv_file, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        inserted = 0
        for row in rows:
            try:
                cur.execute("""
                    INSERT INTO deals (
                        source, restaurant_name, bank, card, card_type,
                        discount_pct, savings_pkr, cap, valid_days, order_type,
                        cities, offer_details, source_url, scraped_at,
                        restaurant_name_clean, deal_type
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (
                    row.get('source',''), row.get('restaurant_name',''),
                    row.get('bank',''), row.get('card',''), row.get('card_type',''),
                    parse_float(row.get('discount_pct')), parse_float(row.get('savings_pkr')),
                    row.get('cap',''), row.get('valid_days',''), row.get('order_type',''),
                    row.get('cities',''), row.get('offer_details',''),
                    row.get('source_url',''), parse_date(row.get('scraped_at')),
                    row.get('restaurant_name_clean', row.get('restaurant_name','')),
                    row.get('deal_type','Bank Deal')
                ))
                inserted += 1
            except:
                continue

        conn.commit()
        total += inserted
        print(f"  {csv_file}: {inserted} rows inserted")

    # Update log
    cur.execute("UPDATE scrape_logs SET records_scraped=%s, status=%s WHERE id=(SELECT MAX(id) FROM scrape_logs)",
                (total, "completed"))
    conn.commit()
    cur.close()
    conn.close()
    print(f"\nDONE! Total {total} rows uploaded to Neon DB")

if __name__ == "__main__":
    upload()
