import requests, json

API_BASE = "https://web-production-4ef2c.up.railway.app"

def api(endpoint, params=None):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", params=params or {}, timeout=10)
        return r.json()
    except:
        return {}

m = api("/api/metrics")
banks = api("/api/banks").get("banks", [])
best_deals = api("/api/best-deals", {"limit": 10}).get("best_deals", [])
restaurants = api("/api/restaurants").get("restaurants", [])
restaurants = [r for r in restaurants if r.get("restaurant_name_clean","").lower() not in ["unknown",""]]

BANK_COLORS = {
    "HBL": "#ef4444", "Habib Bank Limited": "#ef4444",
    "Meezan Bank": "#10b981", "UBL": "#f97316",
    "Bank Alfalah": "#3b82f6", "MCB": "#8b5cf6",
    "Standard Chartered": "#06b6d4", "Faysal Bank": "#f59e0b",
    "Askari Bank Limited": "#ec4899", "National Bank of Pakistan": "#84cc16",
    "Allied Bank": "#a78bfa",
}

def chip(bank):
    c = BANK_COLORS.get(bank, "#86948a")
    b = bank[:14]
    return f'<span style="background:{c}22;color:{c};border:1px solid {c}44;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;font-family:JetBrains Mono,monospace;text-transform:uppercase;display:inline-block;">{b}</span>'

def bar(label, count, max_count, note=""):
    pct = round(count/max_count*100) if max_count else 0
    n = note or f"{count:,}"
    return f'''<div style="margin-bottom:13px;">
<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;">
<span style="color:#E5E1E4;font-weight:600;">{label}</span>
<span style="color:#4edea3;font-family:JetBrains Mono,monospace;font-weight:700;font-size:12px;">{n}</span>
</div>
<div style="height:5px;background:#27272a;border-radius:999px;overflow:hidden;">
<div style="height:100%;width:{pct}%;background:#10b981;border-radius:999px;box-shadow:0 0 6px rgba(16,185,129,0.4);"></div>
</div></div>'''

def kpi(icon, label, val, trend):
    return f'''<div class="kpi-card">
<div style="display:flex;justify-content:space-between;align-items:start;">
<span style="font-size:20px;">{icon}</span>
<span style="font-size:10px;color:#4edea3;font-family:JetBrains Mono,monospace;font-weight:700;">&#x25CF; {trend}</span>
</div>
<div>
<div style="font-size:10px;color:#bbcabf;text-transform:uppercase;letter-spacing:0.07em;font-family:JetBrains Mono,monospace;margin-bottom:4px;">{label}</div>
<div style="font-size:26px;font-weight:800;color:#E5E1E4;line-height:1;">{val}</div>
</div></div>'''

# KPIs
kpis_html = (
    kpi("🎯","Total Deals",f"{m.get('total_deals',0):,}","Live") +
    kpi("🍽️","Restaurants",f"{m.get('total_restaurants',0):,}","Covered") +
    kpi("🏦","Partner Banks",str(m.get('total_banks',0)),"Active") +
    kpi("📉","Avg Discount",str(m.get('avg_discount_pct',0))+"%","Market") +
    kpi("⭐","Best Discount",str(int(m.get('max_discount_pct',0)))+"%","Top Deal")
)

# Banks bars
banks_html = "".join(bar(b["bank"], b["deal_count"], banks[0]["deal_count"] if banks else 1, f"{b['deal_count']:,} &middot; {float(b.get('avg_discount') or 0):.1f}%") for b in banks[:8])

# City bars
cities_html = ""
for city, cnt, c in [("Lahore",2179,"#10b981"),("Karachi",1933,"#4edea3"),("Islamabad",756,"#6ffbbe"),("Faisalabad",8,"#34d399")]:
    pct = round(cnt/4876*100)
    cities_html += f'''<div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
<div style="width:10px;height:10px;border-radius:50%;background:{c};box-shadow:0 0 6px {c};flex-shrink:0;"></div>
<div style="flex:1;">
<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;">
<span style="color:#E5E1E4;font-weight:600;">{city}</span>
<span style="color:{c};font-family:JetBrains Mono,monospace;font-weight:700;font-size:12px;">{cnt:,}</span>
</div>
<div style="height:4px;background:#27272a;border-radius:999px;overflow:hidden;">
<div style="height:100%;width:{pct}%;background:{c};border-radius:999px;"></div>
</div></div>
<span style="font-size:11px;color:#bbcabf;font-family:JetBrains Mono,monospace;width:32px;text-align:right;">{pct}%</span>
</div>'''

# Insight cards
top_bank = banks[0]["bank"] if banks else "N/A"
insights_html = ""
for icon, label, val in [("🏆","Most Active Bank",top_bank),("📍","Top City","Lahore"),("📉","Avg Saving",str(m.get('avg_discount_pct',0))+"% off"),("🔄","Auto Update","Daily 8 AM")]:
    insights_html += f'''<div style="background:#18181b;border:1px solid #27272a;border-radius:10px;padding:14px;display:flex;align-items:center;gap:12px;">
<div style="width:36px;height:36px;background:rgba(16,185,129,0.1);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:18px;">{icon}</div>
<div>
<div style="font-size:10px;color:#bbcabf;text-transform:uppercase;letter-spacing:0.06em;font-family:JetBrains Mono,monospace;">{label}</div>
<div style="font-size:14px;font-weight:700;color:#E5E1E4;margin-top:2px;">{val}</div>
</div></div>'''

# Recommended deals
emojis = ["🍔","🍕","🥩"]
rec_html = ""
for i, d in enumerate(best_deals[:3]):
    name = (d.get("restaurant_name_clean") or d.get("restaurant_name","?"))[:24]
    bank = d.get("bank","?")
    disc = int(d.get("discount_pct",0))
    city = (d.get("cities") or "")[:22]
    rec_html += f'''<div class="deal-card">
<div class="deal-card-img"><span>{emojis[i%3]}</span>
<span class="deal-badge">{disc}% OFF</span>
<span class="deal-bank-badge">{bank[:12].upper()}</span>
<span style="position:absolute;top:10px;right:10px;"><span class="pulse-dot"></span></span>
</div>
<div class="deal-body">
<div class="deal-name">{name}</div>
<div class="deal-city">{city}</div>
<div class="deal-footer">
<span class="deal-days">All Days</span>
<button class="redeem-btn">REDEEM</button>
</div></div></div>'''

# Featured banner
if best_deals:
    bd = best_deals[0]
    fd = int(bd.get("discount_pct",0))
    fn = (bd.get("restaurant_name_clean") or bd.get("restaurant_name","?"))[:24]
    fb = bd.get("bank","?")
    fc = (bd.get("cities","Pakistan"))[:30]
    featured_html = f'''<div class="featured-banner">
<div class="featured-bg"></div>
<div class="featured-content">
<div class="featured-tag">
<span class="featured-badge">DEAL OF THE DAY</span>
<span class="featured-live"><span class="pulse-dot"></span> LIVE INTELLIGENCE</span>
</div>
<div class="featured-title">{fd}% Off at {fn}<br><span style="color:#10b981;">with {fb}</span></div>
<div class="featured-sub">Valid on all card types &middot; {fc}</div>
</div>
<div class="featured-pct">{fd}%</div>
</div>'''
else:
    featured_html = ""

# Similar deals
sim_html = ""
for d in best_deals[:5]:
    name = (d.get("restaurant_name_clean") or d.get("restaurant_name","?"))[:20]
    bank = d.get("bank","?")[:16]
    disc = int(d.get("discount_pct",0))
    sim_html += f'''<div class="sim-deal">
<div class="sim-icon">🍽️</div>
<div style="flex:1;min-width:0;">
<div class="sim-name">{name}</div>
<div class="sim-bank">{bank}</div>
</div>
<div class="sim-disc">{disc}%</div>
</div>'''

# Bank options
bank_opts_html = "".join(f'<option value="{b["bank"]}">{b["bank"]}</option>' for b in banks[:15])
bank_opts_html2 = "".join(f'<option value="{b["bank"]}">{b["bank"]}</option>' for b in banks[:10])

# Vertical chart
vchart_html = ""
if banks:
    mx = banks[0]["deal_count"]
    for b in banks[:10]:
        pct = round(b["deal_count"]/mx*100)
        vchart_html += f'''<div class="vbar" title="{b["bank"]}: {b["deal_count"]} deals">
<div class="vbar-count">{b["deal_count"]}</div>
<div class="vbar-fill" style="height:{pct}%;"></div>
<div class="vbar-label">{b["bank"][:7]}</div>
</div>'''

# Bank table rows
bank_rows_html = ""
if banks:
    mx = banks[0]["deal_count"]
    for b in banks:
        avg = float(b.get("avg_discount") or 0)
        pct = round(b["deal_count"]/mx*100)
        bank_rows_html += f'''<tr onmouseover="this.style.background='rgba(255,255,255,0.02)'" onmouseout="this.style.background=''" style="cursor:pointer;transition:background 0.15s;">
<td style="font-weight:600;">{b["bank"]}</td>
<td style="font-family:JetBrains Mono,monospace;">{b["deal_count"]:,}</td>
<td style="font-family:JetBrains Mono,monospace;font-weight:700;color:#4edea3;">{avg:.1f}%</td>
<td><div style="width:80px;height:4px;background:#27272a;border-radius:999px;overflow:hidden;"><div style="height:100%;width:{pct}%;background:#10b981;border-radius:999px;"></div></div></td>
<td style="font-family:JetBrains Mono,monospace;font-size:12px;color:#4edea3;">&#9650; {avg:.1f}%</td>
</tr>'''

# Leaderboard
medals = ["🥇","🥈","🥉","4️⃣","5️⃣","6️⃣"]
leaders_html = ""
for i, b in enumerate(banks[:6]):
    avg = float(b.get("avg_discount") or 0)
    bg = "rgba(16,185,129,0.08)" if i==0 else "transparent"
    border = "rgba(16,185,129,0.25)" if i==0 else "rgba(255,255,255,0.04)"
    leaders_html += f'''<div class="leader-item" style="background:{bg};border:1px solid {border};border-radius:8px;">
<div class="leader-medal">{medals[i]}</div>
<div>
<div class="leader-name">{b["bank"]}</div>
<div class="leader-meta">{b["deal_count"]} deals &middot; {avg:.1f}% avg</div>
</div></div>'''

# Restaurant grid
food_emojis = ["🍔","🍕","🥩","🍜","☕","🥗","🍱","🌮","🍣","🥘","🍲","🥞"]
resto_grid_html = ""
for i, r in enumerate(restaurants[:12]):
    name = r["restaurant_name_clean"]
    best = int(r["best_discount"]) if r.get("best_discount") else 0
    cnt = r["deal_count"]
    emoji = food_emojis[i % len(food_emojis)]
    safe_name = name.replace("'","").replace('"',"")
    badge = f"{best}% OFF" if best else "DEALS"
    resto_grid_html += f'''<div class="resto-card" onclick="loadRestoDeal('{safe_name}')">
<div class="resto-img"><span>{emoji}</span>
<span style="position:absolute;top:8px;left:8px;background:#10b981;color:#003824;padding:3px 8px;border-radius:999px;font-size:10px;font-weight:800;">{badge}</span>
<span style="position:absolute;top:8px;right:8px;background:rgba(0,0,0,0.55);color:#bbcabf;padding:3px 8px;border-radius:999px;font-size:10px;font-family:JetBrains Mono,monospace;">{cnt} DEALS</span>
</div>
<div class="resto-body">
<div class="resto-name">{name[:26]}</div>
<button class="view-btn" onclick="event.stopPropagation();loadRestoDeal('{safe_name}')">VIEW DEALS &#8594;</button>
</div></div>'''

# Email preview deals
email_deals_html = ""
for d in best_deals[:3]:
    name = (d.get("restaurant_name_clean") or d.get("restaurant_name","?"))[:22]
    bank = d.get("bank","?")[:18]
    disc = int(d.get("discount_pct",0))
    email_deals_html += f'''<div class="email-deal">
<div>
<div class="email-deal-name">{name}</div>
<div class="email-deal-bank">{bank}</div>
</div>
<div class="email-deal-disc">{disc}%</div>
</div>'''

total_deals = m.get("total_deals",6174)

html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<style>
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:'Geist',sans-serif;background:#09090B;color:#E5E1E4;overflow-x:hidden;}
.material-symbols-outlined{font-variation-settings:'FILL' 0,'wght' 400,'GRAD' 0,'opsz' 24;vertical-align:middle;font-size:20px;}
.sidebar{position:fixed;left:0;top:0;height:100vh;width:256px;background:#131315;border-right:1px solid #3c4a42;display:flex;flex-direction:column;justify-content:space-between;padding:20px 0;z-index:100;overflow-y:auto;}
.sidebar-logo{padding:0 16px 18px;border-bottom:1px solid #3c4a42;margin-bottom:12px;}
.sidebar-logo h1{font-size:20px;font-weight:800;color:#4edea3;}
.sidebar-logo p{font-size:11px;color:#bbcabf;margin-top:2px;}
.live-badge{display:inline-flex;align-items:center;gap:6px;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.2);border-radius:999px;padding:3px 10px;margin-top:10px;}
.live-badge span{font-size:10px;color:#4edea3;font-family:'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:0.06em;font-weight:700;}
.pulse-dot{width:7px;height:7px;background:#10b981;border-radius:50%;display:inline-block;animation:pulse 2s infinite;}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(16,185,129,0.7);}70%{box-shadow:0 0 0 6px rgba(16,185,129,0);}100%{box-shadow:0 0 0 0 rgba(16,185,129,0);}}
.nav-item{display:flex;align-items:center;gap:10px;padding:10px 16px;margin:1px 8px;border-radius:6px;cursor:pointer;font-size:11px;font-weight:600;letter-spacing:0.05em;text-transform:uppercase;color:#bbcabf;transition:all 0.15s;text-decoration:none;border:none;background:transparent;width:calc(100% - 16px);}
.nav-item:hover{background:#353437;color:#E5E1E4;}
.nav-item.active{background:#10b981;color:#003824;box-shadow:0 0 12px rgba(16,185,129,0.25);}
.nav-bottom{padding:12px 0 0;border-top:1px solid #3c4a42;margin-top:auto;}
.topbar{position:fixed;left:256px;right:0;top:0;height:58px;background:rgba(9,9,11,0.85);backdrop-filter:blur(12px);border-bottom:1px solid #3c4a42;z-index:99;display:flex;align-items:center;justify-content:space-between;padding:0 28px;}
.topbar-title{font-size:15px;font-weight:700;color:#4edea3;}
.topbar-search{display:flex;align-items:center;gap:8px;background:#1c1b1d;border:1px solid #3c4a42;border-radius:8px;padding:6px 14px;font-size:13px;color:#bbcabf;cursor:pointer;}
.topbar-right{display:flex;align-items:center;gap:14px;}
.topbar-icon{color:#bbcabf;cursor:pointer;font-size:20px;transition:color 0.15s;background:none;border:none;}
.topbar-icon:hover{color:#4edea3;}
.avatar{width:30px;height:30px;background:#353437;border-radius:50%;border:1px solid #3c4a42;display:flex;align-items:center;justify-content:center;cursor:pointer;}
.content{margin-left:256px;margin-top:58px;padding:24px 28px;min-height:calc(100vh - 58px);}
.kpi-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-bottom:22px;}
.kpi-card{background:#18181b;border:1px solid #27272a;border-radius:10px;padding:16px;display:flex;flex-direction:column;justify-content:space-between;height:108px;transition:border-color 0.2s;cursor:pointer;}
.kpi-card:hover{border-color:rgba(16,185,129,0.35);}
.dr-card{background:#18181b;border:1px solid #27272a;border-radius:10px;padding:18px;margin-bottom:16px;transition:border-color 0.2s;}
.dr-card:hover{border-color:rgba(16,185,129,0.25);}
.section-title{font-size:16px;font-weight:700;color:#E5E1E4;margin-bottom:4px;}
.section-sub{font-size:12px;color:#bbcabf;margin-bottom:14px;}
.grid-2{display:grid;grid-template-columns:7fr 5fr;gap:18px;}
.grid-73{display:grid;grid-template-columns:7fr 3fr;gap:18px;}
.grid-3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;}
.grid-4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;}
.grid-2col{display:grid;grid-template-columns:1fr 1fr;gap:12px;}
.grid-64{display:grid;grid-template-columns:6fr 4fr;gap:22px;}
.deal-card{background:#18181b;border:1px solid #27272a;border-radius:12px;overflow:hidden;transition:border-color 0.2s;cursor:pointer;}
.deal-card:hover{border-color:rgba(16,185,129,0.4);}
.deal-card-img{height:110px;background:linear-gradient(135deg,#1a1a1a,#0d1f15);display:flex;align-items:center;justify-content:center;font-size:44px;position:relative;}
.deal-badge{position:absolute;top:10px;left:10px;background:#10b981;color:#003824;padding:3px 10px;border-radius:999px;font-size:10px;font-weight:800;}
.deal-bank-badge{position:absolute;bottom:10px;left:10px;background:rgba(0,0,0,0.65);backdrop-filter:blur(6px);border:1px solid rgba(255,255,255,0.1);padding:3px 8px;border-radius:4px;font-size:10px;font-weight:700;color:#fff;font-family:'JetBrains Mono',monospace;text-transform:uppercase;}
.deal-body{padding:14px;}
.deal-name{font-size:14px;font-weight:700;color:#E5E1E4;margin-bottom:3px;}
.deal-city{font-size:12px;color:#bbcabf;margin-bottom:10px;}
.deal-footer{display:flex;justify-content:space-between;align-items:center;}
.deal-days{font-size:11px;color:#bbcabf;font-family:'JetBrains Mono',monospace;}
.redeem-btn{background:#10b981;color:#003824;border:none;padding:4px 12px;border-radius:6px;font-size:10px;font-weight:700;cursor:pointer;font-family:'Geist',sans-serif;letter-spacing:0.05em;text-transform:uppercase;}
.resto-card{background:#18181b;border:1px solid #27272a;border-radius:12px;overflow:hidden;transition:border-color 0.2s;cursor:pointer;margin-bottom:8px;}
.resto-card:hover{border-color:rgba(16,185,129,0.4);}
.resto-img{height:100px;background:linear-gradient(135deg,#1a1a1a,#0d1a10);display:flex;align-items:center;justify-content:center;font-size:40px;position:relative;}
.resto-body{padding:12px;}
.resto-name{font-size:13px;font-weight:700;color:#E5E1E4;margin-bottom:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.view-btn{width:100%;background:#27272a;border:1px solid #3c4a42;color:#E5E1E4;padding:7px;border-radius:6px;font-size:10px;font-weight:700;cursor:pointer;font-family:'Geist',sans-serif;letter-spacing:0.05em;text-transform:uppercase;transition:all 0.15s;}
.view-btn:hover{border-color:#10b981;color:#10b981;}
.leader-item{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:8px;margin-bottom:6px;transition:all 0.15s;cursor:pointer;}
.leader-item:hover{background:rgba(255,255,255,0.04);}
.leader-medal{font-size:18px;}
.leader-name{font-size:13px;font-weight:600;color:#E5E1E4;}
.leader-meta{font-size:11px;color:#4edea3;font-family:'JetBrains Mono',monospace;}
.filter-bar{background:#18181b;border:1px solid #27272a;border-radius:12px;padding:16px 20px;margin-bottom:18px;display:flex;gap:16px;align-items:flex-end;flex-wrap:wrap;}
.filter-group{display:flex;flex-direction:column;gap:5px;}
.filter-label{font-size:10px;color:#bbcabf;text-transform:uppercase;letter-spacing:0.05em;font-family:'JetBrains Mono',monospace;font-weight:700;}
.filter-select{background:#1c1b1d;border:1px solid #3c4a42;border-radius:7px;color:#E5E1E4;padding:7px 12px;font-family:'Geist',sans-serif;font-size:13px;outline:none;cursor:pointer;min-width:140px;}
.filter-select:focus{border-color:#10b981;}
.filter-btn{background:#10b981;color:#003824;border:none;padding:8px 20px;border-radius:7px;font-size:11px;font-weight:700;cursor:pointer;font-family:'Geist',sans-serif;letter-spacing:0.05em;text-transform:uppercase;transition:all 0.15s;}
.filter-btn:hover{opacity:0.9;box-shadow:0 0 16px rgba(16,185,129,0.3);}
.featured-banner{position:relative;overflow:hidden;border-radius:14px;border:1px solid #3c4a42;height:180px;margin-bottom:18px;background:linear-gradient(135deg,#0d1f15,#091209);display:flex;align-items:center;padding:28px;}
.featured-bg{position:absolute;inset:0;background:linear-gradient(to right,rgba(0,0,0,0.85),rgba(0,0,0,0.3));}
.featured-content{position:relative;z-index:1;flex:1;}
.featured-tag{display:inline-flex;align-items:center;gap:8px;margin-bottom:8px;}
.featured-badge{background:#10b981;color:#003824;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;font-family:'JetBrains Mono',monospace;}
.featured-live{font-size:10px;color:#4edea3;font-family:'JetBrains Mono',monospace;display:flex;align-items:center;gap:4px;}
.featured-title{font-size:26px;font-weight:800;color:#fff;line-height:1.2;}
.featured-sub{font-size:13px;color:#bbcabf;margin-top:8px;}
.featured-pct{font-family:'JetBrains Mono',monospace;font-size:80px;font-weight:800;color:#10b981;opacity:0.12;position:absolute;right:24px;}
.chip{display:inline-block;padding:3px 12px;border-radius:999px;font-size:11px;font-weight:600;cursor:pointer;transition:all 0.15s;border:1px solid #3c4a42;background:#18181b;color:#bbcabf;margin:3px;}
.chip:hover{border-color:rgba(16,185,129,0.4);color:#4edea3;}
.chip.active{background:rgba(16,185,129,0.12);border-color:rgba(16,185,129,0.4);color:#4edea3;}
.insight-card{background:#18181b;border:1px solid #27272a;border-radius:10px;padding:14px;display:flex;align-items:center;gap:12px;}
.sim-deal{background:#18181b;border:1px solid #27272a;border-radius:8px;padding:12px;margin-bottom:8px;display:flex;gap:10px;align-items:center;cursor:pointer;transition:border-color 0.2s;}
.sim-deal:hover{border-color:rgba(16,185,129,0.4);}
.sim-icon{width:38px;height:38px;background:rgba(16,185,129,0.08);border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0;}
.sim-name{font-weight:600;font-size:12px;color:#E5E1E4;}
.sim-bank{font-size:11px;color:#bbcabf;margin-top:2px;}
.sim-disc{font-family:'JetBrains Mono',monospace;font-size:15px;font-weight:700;color:#4edea3;flex-shrink:0;}
.savings-box{background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.2);border-radius:10px;padding:16px;margin-top:14px;}
.dr-table{width:100%;border-collapse:collapse;font-size:13px;}
.dr-table th{padding:10px 14px;font-family:'JetBrains Mono',monospace;font-size:10px;color:#bbcabf;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:rgba(255,255,255,0.02);border-bottom:1px solid #27272a;}
.dr-table td{padding:11px 14px;border-bottom:1px solid rgba(255,255,255,0.04);color:#E5E1E4;}
.discount-val{font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:700;color:#4edea3;}
.search-hero{text-align:center;padding:24px 0 18px;}
.search-hero h2{font-size:30px;font-weight:800;color:#E5E1E4;margin-bottom:6px;}
.search-hero h2 span{color:#4edea3;}
.search-wrap{position:relative;max-width:600px;margin:0 auto 14px;}
.search-input{width:100%;background:#18181b;border:1px solid #3c4a42;border-radius:999px;padding:14px 20px 14px 50px;font-size:14px;color:#E5E1E4;font-family:'Geist',sans-serif;outline:none;transition:border-color 0.2s;}
.search-input:focus{border-color:#10b981;box-shadow:0 0 0 1px rgba(16,185,129,0.3);}
.search-icon{position:absolute;left:18px;top:50%;transform:translateY(-50%);color:#bbcabf;font-size:20px;}
.vchart{display:flex;align-items:flex-end;justify-content:space-between;height:140px;gap:5px;padding:0 4px;margin-bottom:14px;}
.vbar{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;cursor:pointer;}
.vbar-fill{width:100%;background:rgba(16,185,129,0.2);border-radius:3px 3px 0 0;transition:background 0.2s;min-height:4px;}
.vbar:hover .vbar-fill{background:rgba(16,185,129,0.5);}
.vbar-count{font-size:9px;color:#4edea3;font-family:'JetBrains Mono',monospace;font-weight:700;}
.vbar-label{font-size:8px;color:#bbcabf;font-family:'JetBrains Mono',monospace;transform:rotate(-25deg);white-space:nowrap;}
.step-wrap{display:flex;align-items:center;gap:12px;margin-bottom:14px;}
.step-num{width:28px;height:28px;border-radius:50%;background:rgba(16,185,129,0.15);border:1px solid rgba(16,185,129,0.3);color:#4edea3;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:11px;font-family:'JetBrains Mono',monospace;flex-shrink:0;}
.step-title{font-size:16px;font-weight:700;color:#E5E1E4;}
.rec-card{background:#18181b;border:1px solid #27272a;border-radius:12px;padding:16px;margin-bottom:12px;display:flex;gap:14px;align-items:center;cursor:pointer;transition:border-color 0.2s;}
.rec-card:hover{border-color:rgba(16,185,129,0.4);}
.rec-icon{width:52px;height:52px;background:rgba(16,185,129,0.08);border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:24px;flex-shrink:0;}
.rec-bank{background:rgba(16,185,129,0.12);color:#4edea3;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:700;font-family:'JetBrains Mono',monospace;}
.rec-name{font-weight:700;font-size:14px;color:#E5E1E4;margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.rec-disc{font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:700;color:#4edea3;flex-shrink:0;}
.chat-wrap{max-width:780px;margin:0 auto;}
.chat-msg-user{display:flex;justify-content:flex-end;margin-bottom:12px;}
.chat-bubble-user{background:#353437;border:1px solid #3c4a42;border-radius:12px;border-top-right-radius:2px;padding:12px 16px;max-width:70%;font-size:14px;color:#E5E1E4;}
.chat-msg-bot{display:flex;gap:10px;margin-bottom:12px;}
.bot-avatar{width:32px;height:32px;background:rgba(16,185,129,0.15);border:1px solid rgba(16,185,129,0.3);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;flex-shrink:0;}
.chat-bubble-bot{background:#1c1b1d;border:1px solid #3c4a42;border-radius:12px;border-top-left-radius:2px;padding:12px 16px;max-width:75%;font-size:14px;color:#E5E1E4;line-height:1.6;}
.chat-input-wrap{background:#1c1b1d;border:1px solid #3c4a42;border-radius:12px;padding:12px 16px;display:flex;gap:10px;align-items:center;margin-top:14px;transition:border-color 0.2s;}
.chat-input-wrap:focus-within{border-color:#10b981;}
.chat-input{flex:1;background:transparent;border:none;outline:none;font-size:14px;color:#E5E1E4;font-family:'Geist',sans-serif;}
.chat-input::placeholder{color:#6b7280;}
.send-btn{background:#10b981;color:#003824;border:none;width:36px;height:36px;border-radius:8px;cursor:pointer;font-size:16px;display:flex;align-items:center;justify-content:center;transition:all 0.15s;flex-shrink:0;}
.send-btn:hover{opacity:0.85;transform:scale(1.05);}
.email-preview{background:#fff;border-radius:12px;overflow:hidden;border:1px solid #e5e7eb;box-shadow:0 4px 24px rgba(0,0,0,0.4);}
.email-header{background:#f3f4f6;padding:12px 16px;display:flex;align-items:center;gap:10px;border-bottom:1px solid #e5e7eb;}
.email-avatar{width:32px;height:32px;background:#10b981;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-size:14px;}
.email-from{font-weight:700;font-size:12px;color:#111827;}
.email-to{font-size:10px;color:#6b7280;}
.email-body{padding:16px;}
.email-title{font-weight:700;font-size:14px;color:#111827;margin-bottom:12px;}
.email-deal{border:1px solid #e5e7eb;border-radius:8px;padding:12px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;background:#f9fafb;}
.email-deal-name{font-weight:700;font-size:13px;color:#111827;}
.email-deal-bank{font-size:11px;color:#6b7280;margin-top:2px;}
.email-deal-disc{font-weight:800;font-size:18px;color:#10b981;font-family:monospace;}
.email-cta{background:#10b981;color:#fff;padding:10px;border-radius:6px;text-align:center;font-weight:700;font-size:13px;margin-top:8px;cursor:pointer;}
.email-footer{padding:10px 16px;background:#f9fafb;border-top:1px solid #e5e7eb;text-align:center;font-size:10px;color:#9ca3af;}
.page{display:none;}
.page.active{display:block;}
input[type=range]{accent-color:#10b981;width:100%;cursor:pointer;}
::-webkit-scrollbar{width:4px;}
::-webkit-scrollbar-track{background:#09090B;}
::-webkit-scrollbar-thumb{background:#3c4a42;border-radius:2px;}
</style>
</head>
<body>
<aside class="sidebar">
<div>
<div class="sidebar-logo">
<h1>DealRadar</h1>
<p>Pakistan's Deal Intelligence</p>
<div class="live-badge"><span class="pulse-dot"></span><span>Live Data</span></div>
</div>
<nav>
<button class="nav-item active" onclick="showPage('dashboard',this)"><span class="material-symbols-outlined">dashboard</span> Dashboard</button>
<button class="nav-item" onclick="showPage('deals',this)"><span class="material-symbols-outlined">local_offer</span> Best Deals</button>
<button class="nav-item" onclick="showPage('banks',this)"><span class="material-symbols-outlined">account_balance</span> Bank Intel</button>
<button class="nav-item" onclick="showPage('resto',this)"><span class="material-symbols-outlined">restaurant</span> Resto Explorer</button>
<button class="nav-item" onclick="showPage('rec',this)"><span class="material-symbols-outlined">auto_awesome</span> Recommendations</button>
<button class="nav-item" onclick="showPage('ai',this)"><span class="material-symbols-outlined">smart_toy</span> AI Assistant</button>
<button class="nav-item" onclick="showPage('alerts',this)"><span class="material-symbols-outlined">notifications_active</span> Email Alerts</button>
</nav>
</div>
<div class="nav-bottom">
<button class="nav-item"><span class="material-symbols-outlined">account_circle</span> Profile</button>
<button class="nav-item"><span class="material-symbols-outlined">settings</span> Settings</button>
</div>
</aside>
<header class="topbar">
<div class="topbar-title" id="topbar-title">Executive Dashboard</div>
<div class="topbar-search"><span class="material-symbols-outlined" style="font-size:16px;">search</span><span style="font-size:13px;">Search intel...</span><span style="font-size:10px;color:#3c4a42;border:1px solid #3c4a42;padding:1px 5px;border-radius:3px;font-family:'JetBrains Mono',monospace;margin-left:8px;">&#x2318;K</span></div>
<div class="topbar-right">
<button class="topbar-icon material-symbols-outlined">notifications</button>
<button class="topbar-icon material-symbols-outlined">help</button>
<button class="topbar-icon material-symbols-outlined">logout</button>
<div class="avatar">&#128100;</div>
</div>
</header>
<main class="content">
"""

# PAGE 1
html += f"""<div class="page active" id="page-dashboard">
<div class="kpi-grid">{kpis_html}</div>
<div class="grid-2" style="margin-bottom:18px;">
<div class="dr-card"><div class="section-title">Top 8 Banks by Deal Count</div><div class="section-sub">Live deal count distribution</div>{banks_html}</div>
<div class="dr-card"><div class="section-title">City Distribution</div><div class="section-sub">Deals across Pakistan</div><div style="margin-top:8px;">{cities_html}</div></div>
</div>
<div class="grid-4" style="margin-bottom:22px;">{insights_html}</div>
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
<div style="font-size:16px;font-weight:700;color:#E5E1E4;display:flex;align-items:center;gap:8px;"><span style="color:#4edea3;">&#10024;</span> Recommended For You</div>
<span style="font-size:12px;color:#4edea3;cursor:pointer;font-weight:600;">View All &#8594;</span>
</div>
<div class="grid-3">{rec_html}</div>
</div>"""

# PAGE 2
html += f"""<div class="page" id="page-deals">
<div class="filter-bar">
<div class="filter-group"><span class="filter-label">&#127961; City</span><select class="filter-select" id="f-city" onchange="filterDeals()"><option value="">All Pakistan</option><option>Lahore</option><option>Karachi</option><option>Islamabad</option><option>Faisalabad</option></select></div>
<div class="filter-group"><span class="filter-label">&#127981; Bank</span><select class="filter-select" id="f-bank" onchange="filterDeals()">{bank_opts_html}</select></div>
<div class="filter-group"><span class="filter-label">&#128200; Min Discount: <span id="disc-label">10%</span></span><input type="range" min="0" max="60" value="10" style="width:160px;" oninput="document.getElementById('disc-label').textContent=this.value+'%';filterDeals();" id="f-disc"></div>
<button class="filter-btn" onclick="filterDeals()">Apply Filters</button>
</div>
<div class="grid-73">
<div>
{featured_html}
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
<div style="font-size:15px;font-weight:700;color:#E5E1E4;">Verified Discounts <span id="deal-count" style="color:#bbcabf;font-weight:400;font-size:13px;">(loading...)</span></div>
<div style="display:flex;gap:8px;"><div style="padding:5px 10px;background:#18181b;border:1px solid #27272a;border-radius:6px;color:#bbcabf;font-size:11px;cursor:pointer;">&#8597; Sort</div><div style="padding:5px 10px;background:#18181b;border:1px solid #27272a;border-radius:6px;color:#bbcabf;font-size:11px;cursor:pointer;">&#8681; Export</div></div>
</div>
<div style="background:#18181b;border:1px solid #27272a;border-radius:12px;overflow:hidden;">
<table class="dr-table"><thead><tr><th>Restaurant</th><th>Bank / Card</th><th>Discount</th><th>City</th><th>Valid Days</th><th>Order Type</th></tr></thead>
<tbody id="deals-tbody"><tr><td colspan="6" style="text-align:center;padding:30px;color:#bbcabf;">Loading deals...</td></tr></tbody></table>
<div style="padding:10px 16px;background:rgba(255,255,255,0.01);border-top:1px solid #27272a;"><span id="showing-count" style="font-size:12px;color:#bbcabf;font-family:'JetBrains Mono',monospace;"></span></div>
</div>
</div>
<div>
<div style="font-size:15px;font-weight:700;color:#E5E1E4;margin-bottom:12px;display:flex;align-items:center;gap:6px;"><span style="color:#4edea3;">&#10024;</span> Similar Deals</div>
{sim_html}
<div class="savings-box">
<div style="font-size:10px;color:#4edea3;font-family:'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:8px;">&#128202; Projected Savings</div>
<div style="font-size:28px;font-weight:800;color:#fff;">PKR <span id="savings-val">3,500</span></div>
<div style="font-size:12px;color:#bbcabf;margin-top:4px;">Based on selected filters</div>
</div>
</div>
</div>
</div>"""

# PAGE 3
html += f"""<div class="page" id="page-banks">
<div class="grid-2" style="margin-bottom:18px;">
<div class="dr-card">
<div class="section-title">Market Share Matrix</div>
<div class="section-sub">Live deal count distribution &middot; <span style="color:#4edea3;font-family:'JetBrains Mono',monospace;font-size:11px;">&#9679; Live Feed</span></div>
<div class="vchart">{vchart_html}</div>
<div style="border-top:1px solid #27272a;padding-top:14px;">{banks_html}</div>
</div>
<div class="dr-card">
<div style="font-size:15px;font-weight:700;color:#E5E1E4;margin-bottom:14px;display:flex;align-items:center;gap:8px;">&#127942; Performance Leaders</div>
{leaders_html}
</div>
</div>
<div style="font-size:16px;font-weight:700;color:#E5E1E4;margin-bottom:12px;">Global Comparison Table</div>
<div style="background:#18181b;border:1px solid #27272a;border-radius:12px;overflow:hidden;">
<div style="padding:10px 16px;background:rgba(255,255,255,0.02);border-bottom:1px solid #27272a;display:flex;justify-content:space-between;">
<span style="font-size:10px;color:#bbcabf;font-family:'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:0.07em;">GLOBAL COMPARISON TABLE</span>
<span style="font-size:10px;color:#4edea3;font-family:'JetBrains Mono',monospace;">&#9679; Live Feed</span>
</div>
<table class="dr-table"><thead><tr><th>Bank Entity</th><th>Total Deals</th><th>Avg Discount</th><th>Market Share</th><th>Trend</th></tr></thead>
<tbody>{bank_rows_html}</tbody></table>
</div>
</div>"""

# PAGE 4
html += f"""<div class="page" id="page-resto">
<div class="search-hero">
<h2>Discover the Best <span>Culinary Intelligence</span></h2>
<p style="font-size:13px;color:#bbcabf;margin-bottom:18px;">Search 1,300+ restaurants with verified bank deals across Pakistan</p>
<div class="search-wrap">
<span class="material-symbols-outlined search-icon">search</span>
<input type="text" class="search-input" id="resto-search" placeholder="Search restaurants... (KFC, Pizza Hut, Kolachi...)" oninput="debounceSearch(this.value)">
</div>
<div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;">
<span class="chip active" onclick="setSearch('KFC')">KFC</span>
<span class="chip" onclick="setSearch('Pizza Hut')">Pizza Hut</span>
<span class="chip" onclick="setSearch('Subway')">Subway</span>
<span class="chip" onclick="setSearch('Hardees')">Hardees</span>
<span class="chip" onclick="setSearch('Bar.B.Q Tonight')">Bar.B.Q Tonight</span>
</div>
</div>
<div id="resto-grid-wrap">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
<div style="font-size:16px;font-weight:700;color:#E5E1E4;">Verified Partners <span style="background:#27272a;color:#bbcabf;padding:2px 8px;border-radius:4px;font-size:11px;font-family:'JetBrains Mono',monospace;margin-left:8px;">{len(restaurants)} Found</span></div>
</div>
<div class="grid-3">{resto_grid_html}</div>
</div>
<div id="resto-deals-wrap" style="display:none;">
<button onclick="backToResto()" style="background:#18181b;border:1px solid #27272a;color:#bbcabf;padding:7px 16px;border-radius:6px;font-size:12px;cursor:pointer;margin-bottom:16px;font-family:'Geist',sans-serif;">&#8592; Back to all restaurants</button>
<div id="resto-deals-content"></div>
</div>
</div>"""

# PAGE 5
html += f"""<div class="page" id="page-rec">
<div style="font-size:28px;font-weight:800;color:#E5E1E4;margin-bottom:6px;">Personalized Deal Finder</div>
<div style="font-size:13px;color:#bbcabf;margin-bottom:22px;">Configure your preferences to unlock hyper-relevant financial discounts.</div>
<div class="dr-card" style="max-width:700px;">
<div class="step-wrap"><div class="step-num">01</div><div class="step-title">Select Your Bank</div></div>
<select class="filter-select" id="rec-bank" style="margin-bottom:20px;width:280px;">{bank_opts_html2}</select>
<div class="step-wrap"><div class="step-num">02</div><div class="step-title">Select Your City</div></div>
<div style="display:flex;gap:8px;margin-bottom:20px;">
<span class="chip active" onclick="selCity(this,'Lahore')">Lahore</span>
<span class="chip" onclick="selCity(this,'Karachi')">Karachi</span>
<span class="chip" onclick="selCity(this,'Islamabad')">Islamabad</span>
<span class="chip" onclick="selCity(this,'Faisalabad')">Faisalabad</span>
</div>
<div class="step-wrap"><div class="step-num">03</div><div class="step-title">Minimum Discount: <span id="rec-disc-label" style="color:#4edea3;">20%</span></div></div>
<input type="range" min="10" max="50" value="20" style="width:280px;margin-bottom:24px;" oninput="document.getElementById('rec-disc-label').textContent=this.value+'%'" id="rec-disc">
<button class="filter-btn" onclick="findRec()" style="padding:12px 32px;font-size:13px;">&#127919; Find My Deals</button>
</div>
<div id="rec-results" style="display:none;margin-top:20px;">
<div style="font-size:10px;color:#4edea3;font-family:'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:4px;">Intelligence Report</div>
<div style="font-size:18px;font-weight:700;color:#E5E1E4;margin-bottom:16px;" id="rec-title">Top Personalized Matches</div>
<div class="grid-2col" id="rec-cards"></div>
</div>
</div>"""

# PAGE 6
html += """<div class="page" id="page-ai">
<div style="text-align:center;padding:24px 0 18px;">
<div style="position:relative;display:inline-block;margin-bottom:14px;">
<div style="width:58px;height:58px;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.3);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:26px;margin:0 auto;">&#129302;</div>
<span class="pulse-dot" style="position:absolute;top:2px;right:2px;"></span>
</div>
<div style="font-size:22px;font-weight:800;color:#E5E1E4;">Hello, I'm RadarBot</div>
<div style="color:#bbcabf;font-size:13px;margin-top:6px;max-width:420px;margin:8px auto 0;">Your real-time discount intelligence partner for Pakistan's restaurants and banks.</div>
</div>
<div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-bottom:18px;">
<span class="chip" onclick="sendPrompt('Best HBL deals in Lahore?')">Best HBL deals Lahore?</span>
<span class="chip" onclick="sendPrompt('30%+ restaurants?')">30%+ restaurants?</span>
<span class="chip" onclick="sendPrompt('KFC deals today?')">KFC deals today?</span>
<span class="chip" onclick="sendPrompt('Best bank for dining?')">Best bank for dining?</span>
<span class="chip" onclick="sendPrompt('Meezan Karachi offers?')">Meezan Karachi offers?</span>
</div>
<div class="chat-wrap" id="chat-messages">
<div class="chat-msg-bot"><div class="bot-avatar">&#129302;</div><div class="chat-bubble-bot">Welcome! Ask me about bank deals, restaurant discounts, or market trends across Pakistan. Try clicking a prompt above!</div></div>
</div>
<div class="chat-wrap" style="margin-top:12px;">
<div class="chat-input-wrap">
<input type="text" class="chat-input" id="chat-input" placeholder="Type your query... e.g. 'Best HBL deals in Lahore?'" onkeydown="if(event.key==='Enter')sendChat()">
<button class="send-btn" onclick="sendChat()">&#10148;</button>
</div>
<div style="text-align:center;margin-top:8px;">
<span style="display:inline-flex;align-items:center;gap:6px;background:#18181b;border:1px solid #27272a;padding:4px 12px;border-radius:999px;">
<span class="pulse-dot"></span>
<span style="font-size:10px;color:#bbcabf;font-family:'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:0.06em;">Powered by Radar AI</span>
</span>
</div>
</div>
</div>"""

# PAGE 7
html += f"""<div class="page" id="page-alerts">
<div style="font-size:26px;font-weight:800;color:#E5E1E4;margin-bottom:4px;">Setup Your Deal Alerts</div>
<div style="font-size:13px;color:#bbcabf;margin-bottom:22px;">Get personalized discount reports delivered to your Gmail every day.</div>
<div class="grid-64">
<div>
<div class="dr-card" style="margin-bottom:14px;">
<div class="step-wrap"><div class="step-num">1</div><div class="step-title">Connect Your Gmail</div></div>
<p style="color:#bbcabf;font-size:13px;margin-bottom:16px;line-height:1.6;">We'll use your Google Account to send personalized discount reports.</p>
<div onclick="alert('Google OAuth coming soon!')" style="display:inline-flex;align-items:center;gap:10px;background:#fff;color:#111;padding:10px 20px;border-radius:8px;font-weight:700;font-size:14px;cursor:pointer;">&#128274; Sign in with Google</div>
</div>
<div class="dr-card">
<div class="step-wrap"><div class="step-num">2</div><div class="step-title">Alert Preferences</div></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px;">
<div class="filter-group"><span class="filter-label">Bank Card</span><select class="filter-select" id="alert-bank">{bank_opts_html2}</select></div>
<div class="filter-group"><span class="filter-label">&#128205; City</span><select class="filter-select" id="alert-city"><option>Lahore</option><option>Karachi</option><option>Islamabad</option><option>Faisalabad</option></select></div>
<div class="filter-group"><span class="filter-label">&#9200; Alert Time</span><select class="filter-select"><option>8:00 AM Digest</option><option>12:00 PM Lunch Rush</option><option>6:00 PM Dinner</option></select></div>
<div class="filter-group"><span class="filter-label">&#128197; Frequency</span><select class="filter-select"><option>Daily</option><option>Weekdays Only</option><option>Weekends Only</option></select></div>
</div>
<div class="filter-group" style="margin-top:14px;"><span class="filter-label">&#128202; Min Discount: <span id="alert-disc-label">20%</span></span><input type="range" min="10" max="50" value="20" style="width:280px;" oninput="document.getElementById('alert-disc-label').textContent=this.value+'%'"></div>
<button class="filter-btn" style="margin-top:18px;width:100%;padding:12px;" onclick="activateAlerts()">&#128190; Save &amp; Activate Alerts</button>
<div id="alert-success" style="display:none;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.3);border-radius:8px;padding:12px;margin-top:12px;color:#4edea3;font-size:13px;font-weight:600;"></div>
</div>
</div>
<div>
<div style="font-size:15px;font-weight:700;color:#E5E1E4;margin-bottom:12px;">&#128139; Email Preview</div>
<div class="email-preview">
<div class="email-header"><div class="email-avatar">&#128139;</div><div><div class="email-from">DealRadar | Daily Intel</div><div class="email-to">To: you@gmail.com</div></div></div>
<div class="email-body">
<div class="email-title">&#127919; Your Top Deals Today</div>
{email_deals_html}
<div class="email-cta">View All {total_deals:,} Deals &#8594;</div>
</div>
<div class="email-footer">No spam. Unsubscribe with one-click in any email.</div>
</div>
</div>
</div>
</div>"""

# JS
html += f"""
</main>
<script>
const API_BASE = '{API_BASE}';
const BANK_COLORS = {json.dumps(BANK_COLORS)};

function bankChip(bank) {{
    const c = BANK_COLORS[bank] || '#86948a';
    return '<span style="background:'+c+'22;color:'+c+';border:1px solid '+c+'44;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;font-family:JetBrains Mono,monospace;text-transform:uppercase;display:inline-block;">'+bank.substring(0,14)+'</span>';
}}

const PAGE_TITLES = {{dashboard:'Executive Dashboard',deals:'Best Deals Finder',banks:'Bank Intelligence',resto:'Resto Explorer',rec:'Recommendations',ai:'AI Assistant',alerts:'Email Alerts Setup'}};

function showPage(id, el) {{
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.getElementById('page-'+id).classList.add('active');
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    if(el) el.classList.add('active');
    document.getElementById('topbar-title').textContent = PAGE_TITLES[id] || id;
    if(id === 'deals') loadDeals();
}}

async function loadDeals() {{
    const city = document.getElementById('f-city').value;
    const bank = document.getElementById('f-bank').value;
    const disc = parseInt(document.getElementById('f-disc').value);
    const params = new URLSearchParams({{limit:50}});
    if(city) params.append('city', city);
    if(bank) params.append('bank', bank);
    try {{
        const r = await fetch(API_BASE+'/api/best-deals?'+params);
        const data = await r.json();
        let deals = (data.best_deals || []).filter(d => (d.discount_pct || 0) >= disc);
        document.getElementById('deal-count').textContent = '('+deals.length+' results)';
        document.getElementById('showing-count').textContent = 'Showing '+Math.min(30,deals.length)+' of '+deals.length+' deals';
        document.getElementById('savings-val').textContent = (disc*350).toLocaleString();
        const tbody = document.getElementById('deals-tbody');
        if(!deals.length) {{ tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:30px;color:#bbcabf;">No deals found. Try adjusting filters.</td></tr>'; return; }}
        tbody.innerHTML = deals.slice(0,30).map(d => '<tr onmouseover="this.style.background=\'rgba(255,255,255,0.02)\'" onmouseout="this.style.background=\'\'" style="transition:background 0.15s;cursor:pointer;"><td style="font-weight:600;color:#E5E1E4;">'+(d.restaurant_name_clean||d.restaurant_name||'—').substring(0,28)+'</td><td>'+bankChip(d.bank||'—')+'<span style="font-size:10px;color:#bbcabf;margin-left:4px;">'+(d.card||'').substring(0,12)+'</span></td><td><span class="discount-val">'+(d.discount_pct?Math.round(d.discount_pct)+'%':'—')+'</span></td><td style="font-size:12px;color:#bbcabf;">'+(d.cities||'PK').substring(0,18)+'</td><td style="font-size:12px;color:#bbcabf;">'+(d.valid_days||'All Days').substring(0,14)+'</td><td style="font-size:12px;color:#bbcabf;">'+(d.order_type||'—').substring(0,14)+'</td></tr>').join('');
    }} catch(e) {{ document.getElementById('deals-tbody').innerHTML = '<tr><td colspan="6" style="text-align:center;padding:30px;color:#ef4444;">Error loading. Refresh page.</td></tr>'; }}
}}

function filterDeals() {{ if(document.getElementById('page-deals').classList.contains('active')) loadDeals(); }}

function setSearch(val) {{ document.getElementById('resto-search').value = val; loadRestoDeal(val); }}
function backToResto() {{ document.getElementById('resto-grid-wrap').style.display='block'; document.getElementById('resto-deals-wrap').style.display='none'; }}

let searchTimer;
function debounceSearch(val) {{ clearTimeout(searchTimer); if(val.length<2){{backToResto();return;}} searchTimer=setTimeout(()=>loadRestoDeal(val),500); }}

async function loadRestoDeal(name) {{
    document.getElementById('resto-grid-wrap').style.display='none';
    document.getElementById('resto-deals-wrap').style.display='block';
    document.getElementById('resto-deals-content').innerHTML='<div style="text-align:center;padding:40px;color:#bbcabf;">Loading deals...</div>';
    try {{
        const r = await fetch(API_BASE+'/api/deals?restaurant='+encodeURIComponent(name)+'&limit=200');
        const data = await r.json();
        let deals = (data.deals||[]).filter(d => d.bank && d.bank!=='' && d.bank!=='—' && d.bank!=='unknown');
        if(!deals.length) {{ document.getElementById('resto-deals-content').innerHTML='<div style="background:#18181b;border:1px solid #27272a;border-radius:14px;padding:50px;text-align:center;"><div style="font-size:32px;margin-bottom:10px;">&#128269;</div><div style="font-size:18px;font-weight:700;color:#E5E1E4;">No results for &quot;'+name+'&quot;</div><div style="color:#bbcabf;margin-top:8px;">Try: KFC, Pizza Hut, Bar.B.Q Tonight</div></div>'; return; }}
        const dname = deals[0].restaurant_name_clean || deals[0].restaurant_name || name;
        const best = Math.max(...deals.map(d => d.discount_pct||0));
        const bankSet = [...new Set(deals.map(d=>d.bank).filter(Boolean))];
        const rows = deals.map(d => '<tr onmouseover="this.style.background=\'rgba(255,255,255,0.02)\'" onmouseout="this.style.background=\'\'" style="transition:background 0.15s;">'+
            '<td>'+bankChip(d.bank||'—')+'<span style="font-size:10px;color:#bbcabf;margin-left:4px;">'+(d.card||'').substring(0,14)+'</span></td>'+
            '<td><span class="discount-val">'+(d.discount_pct?Math.round(d.discount_pct)+'%':'—')+'</span></td>'+
            '<td style="font-size:12px;color:#bbcabf;">'+(d.valid_days||'All Days').substring(0,16)+'</td>'+
            '<td style="font-size:12px;color:#bbcabf;">'+(d.order_type||'—').substring(0,14)+'</td></tr>').join('');
        document.getElementById('resto-deals-content').innerHTML =
            '<div style="background:rgba(16,185,129,0.06);border:1px solid rgba(16,185,129,0.2);border-radius:14px;padding:20px 24px;margin-bottom:18px;display:flex;justify-content:space-between;align-items:center;">'+
            '<div><div style="font-size:24px;font-weight:800;color:#fff;margin-bottom:6px;">'+dname+'</div>'+
            '<div style="display:flex;gap:16px;margin-bottom:8px;">'+
            '<span style="color:#4edea3;font-size:12px;font-family:\'JetBrains Mono\',monospace;font-weight:700;">'+deals.length+' deals found</span>'+
            '<span style="color:#4edea3;font-size:12px;font-family:\'JetBrains Mono\',monospace;font-weight:700;">Best: '+Math.round(best)+'% off</span>'+
            '<span style="color:#4edea3;font-size:12px;font-family:\'JetBrains Mono\',monospace;font-weight:700;">'+bankSet.length+' banks</span></div>'+
            '<div>'+bankSet.slice(0,5).map(b=>bankChip(b)).join(' ')+'</div></div>'+
            '<div style="font-family:\'JetBrains Mono\',monospace;font-size:56px;font-weight:800;color:#10b981;opacity:0.5;">'+Math.round(best)+'%</div></div>'+
            '<div style="background:#18181b;border:1px solid #27272a;border-radius:12px;overflow:hidden;">'+
            '<table class="dr-table"><thead><tr><th>Bank / Card</th><th>Discount</th><th>Valid Days</th><th>Order Type</th></tr></thead>'+
            '<tbody>'+rows+'</tbody></table></div>';
    }} catch(e) {{ document.getElementById('resto-deals-content').innerHTML='<div style="color:#ef4444;padding:20px;">Error loading deals.</div>'; }}
}}

let recCity = 'Lahore';
function selCity(el, city) {{ document.querySelectorAll('#page-rec .chip').forEach(c=>c.classList.remove('active')); el.classList.add('active'); recCity=city; }}

async function findRec() {{
    const bank = document.getElementById('rec-bank').value;
    const disc = parseInt(document.getElementById('rec-disc').value);
    document.getElementById('rec-results').style.display='block';
    document.getElementById('rec-title').textContent='Top Matches for '+bank+' in '+recCity;
    document.getElementById('rec-cards').innerHTML='<div style="color:#bbcabf;padding:20px;">Loading...</div>';
    try {{
        const r = await fetch(API_BASE+'/api/best-deals?bank='+encodeURIComponent(bank)+'&city='+encodeURIComponent(recCity)+'&limit=10');
        const data = await r.json();
        const deals = (data.best_deals||[]).filter(d=>(d.discount_pct||0)>=disc);
        if(!deals.length) {{ document.getElementById('rec-cards').innerHTML='<div style="text-align:center;padding:32px;color:#bbcabf;background:#18181b;border:1px solid #27272a;border-radius:12px;grid-column:1/-1;"><div style="font-size:28px;margin-bottom:8px;">&#128542;</div><div style="font-size:15px;font-weight:600;color:#E5E1E4;">No deals found</div><div style="font-size:12px;margin-top:6px;">Try lowering discount % or changing city</div></div>'; return; }}
        document.getElementById('rec-cards').innerHTML = deals.slice(0,8).map(d =>
            '<div class="rec-card"><div class="rec-icon">&#127869;</div><div style="flex:1;min-width:0;"><div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:5px;"><span class="rec-bank">'+(d.bank||'?').substring(0,14)+'</span><span class="rec-disc">'+Math.round(d.discount_pct||0)+'%</span></div><div class="rec-name">'+(d.restaurant_name_clean||d.restaurant_name||'?').substring(0,24)+'</div></div></div>'
        ).join('');
    }} catch(e) {{ document.getElementById('rec-cards').innerHTML='<div style="color:#ef4444;">Error loading.</div>'; }}
}}

function sendPrompt(text) {{ document.getElementById('chat-input').value=text; sendChat(); }}

async function sendChat() {{
    const input = document.getElementById('chat-input');
    const q = input.value.trim();
    if(!q) return;
    input.value='';
    const msgs = document.getElementById('chat-messages');
    msgs.innerHTML += '<div class="chat-msg-user"><div class="chat-bubble-user">'+q+'</div></div>';
    msgs.innerHTML += '<div class="chat-msg-bot" id="typing"><div class="bot-avatar">&#129302;</div><div class="chat-bubble-bot" style="color:#bbcabf;">Searching deals...</div></div>';
    msgs.scrollTop = msgs.scrollHeight;
    const params = new URLSearchParams({{limit:5}});
    const ql = q.toLowerCase();
    ['lahore','karachi','islamabad','faisalabad'].forEach(c=>{{ if(ql.includes(c)) params.set('city',c.charAt(0).toUpperCase()+c.slice(1)); }});
    const bmap = {{hbl:'HBL',ubl:'UBL',meezan:'Meezan Bank',alfalah:'Bank Alfalah',mcb:'MCB',scb:'Standard Chartered'}};
    Object.entries(bmap).forEach(([k,v])=>{{ if(ql.includes(k)) params.set('bank',v); }});
    try {{
        const r = await fetch(API_BASE+'/api/best-deals?'+params);
        const data = await r.json();
        const deals = (data.best_deals||[]).filter(d=>d.discount_pct);
        let resp = '';
        if(deals.length) {{
            resp = 'Found <strong>'+deals.length+' deals</strong> for you:<br><br>';
            deals.slice(0,3).forEach(d=>{{ const n=(d.restaurant_name_clean||d.restaurant_name||'?').substring(0,22); resp+='&#127869; <strong>'+n+'</strong> &mdash; <span style="color:#4edea3;font-weight:700;">'+Math.round(d.discount_pct||0)+'% off</span> via '+(d.bank||'?').substring(0,16)+'<br>'; }});
        }} else {{ resp="I couldn't find specific deals. Try: 'Best HBL deals in Lahore?' or 'KFC deals today?'"; }}
        document.getElementById('typing').outerHTML = '<div class="chat-msg-bot"><div class="bot-avatar">&#129302;</div><div class="chat-bubble-bot">'+resp+'</div></div>';
        msgs.scrollTop = msgs.scrollHeight;
    }} catch(e) {{ document.getElementById('typing').outerHTML='<div class="chat-msg-bot"><div class="bot-avatar">&#129302;</div><div class="chat-bubble-bot" style="color:#ef4444;">Error connecting to API.</div></div>'; }}
}}

function activateAlerts() {{
    const bank = document.getElementById('alert-bank').value;
    const city = document.getElementById('alert-city').value;
    const el = document.getElementById('alert-success');
    el.style.display='block';
    el.textContent='Alerts activated! Daily deals for '+bank+' in '+city+' will be sent to your Gmail.';
}}
</script>
</body></html>"""

with open('dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("HTML built successfully!")
print(f"Size: {len(html)} chars")
