import requests
from bs4 import BeautifulSoup

url = "https://propakistani.pk/tools/cards/discounts/lahore/hbl/"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"}

r = requests.get(url, headers=headers, timeout=20)
soup = BeautifulSoup(r.content, 'html.parser')

tables = soup.find_all('table')
print(f"Status: {r.status_code}")
print(f"Tables found: {len(tables)}")

if tables:
    print("\n--- TABLE HEADERS ---")
    for t in tables[:2]:
        headers_row = t.find('tr')
        if headers_row:
            print([th.get_text(strip=True) for th in headers_row.find_all(['th','td'])])
        print("\n--- FIRST 3 ROWS ---")
        for row in t.find_all('tr')[1:4]:
            cols = row.find_all(['td','th'])
            print([c.get_text(strip=True)[:50] for c in cols])
else:
    print("\n--- PAGE TEXT SAMPLE ---")
    print(soup.get_text()[:3000])
