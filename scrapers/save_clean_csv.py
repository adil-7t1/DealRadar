import pandas as pd
import os

print("DealRadar — Data Cleaning Script")
print("="*40)

# Load 3 CSV files
print("Loading CSV files...")
konsacard = pd.read_csv("data/raw/konsacard_deals.csv")
propakistani = pd.read_csv("data/raw/propakistani_bank_deals.csv")
whatsonsale = pd.read_csv("data/raw/whatsonsale_restaurant_deals.csv")

print(f"  KonsaCard:    {len(konsacard)} rows")
print(f"  ProPakistani: {len(propakistani)} rows")
print(f"  WhatsOnSale:  {len(whatsonsale)} rows")

# Merge all 3
df = pd.concat([konsacard, propakistani, whatsonsale], ignore_index=True)
print(f"\nMerged total: {len(df)} rows")

# Clean
print("\nCleaning data...")
df['restaurant_name_clean'] = df['restaurant_name'].str.strip().str.lower().fillna('unknown')
df['bank'] = df['bank'].fillna('unknown')
df['card'] = df['card'].fillna('unknown')
df['cities'] = df['cities'].fillna('Pakistan')
df['discount_pct'] = pd.to_numeric(df['discount_pct'], errors='coerce').fillna(0).astype(int)
df['savings_pkr'] = pd.to_numeric(df['savings_pkr'], errors='coerce').fillna(0).astype(int)

# Deal type
df['deal_type'] = df['source'].map({
    'konsacard': 'Bank Deal',
    'propakistani': 'Bank Deal',
    'whatsonsale': 'Restaurant Deal'
}).fillna('Unknown')

# Remove duplicates
df_clean = df.drop_duplicates(
    subset=['restaurant_name_clean', 'bank', 'discount_pct'],
    keep='first'
)

print(f"After cleaning: {len(df_clean)} unique rows")

# Save
os.makedirs("data/processed", exist_ok=True)
df_clean.to_csv("data/processed/clean_deals.csv", index=False, encoding='utf-8')

print("\n" + "="*40)
print(f"DONE! Saved to data/processed/clean_deals.csv")
print(f"\nSummary:")
print(f"  Clean deals:  {len(df_clean)}")
print(f"  Sources:\n{df_clean['source'].value_counts().to_string()}")
print(f"\n  Top 5 banks:\n{df_clean['bank'].value_counts().head(5).to_string()}")
print(f"\n  Cities:\n{df_clean['cities'].value_counts().head(6).to_string()}")