import streamlit as st
import requests

API_BASE = "https://web-production-4ef2c.up.railway.app"

st.set_page_config(
    page_title="DealRadar",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── MASTER CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Geist', sans-serif !important;
    background: #09090B !important;
    color: #E4E4E7 !important;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem !important; max-width: 100% !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #111113 !important;
    border-right: 1px solid #27272A !important;
}
[data-testid="stSidebar"] .stRadio > div {
    gap: 2px !important;
    flex-direction: column !important;
}
[data-testid="stSidebar"] .stRadio label {
    background: transparent !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 9px 14px !important;
    color: #A1A1AA !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
    transition: all 0.15s !important;
    cursor: pointer !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: #27272A !important;
    color: #E4E4E7 !important;
}
[data-baseweb="radio"]:has(input:checked) > label {
    background: #10b981 !important;
    color: #022c22 !important;
    font-weight: 700 !important;
    box-shadow: 0 0 14px rgba(16,185,129,0.2) !important;
}
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child { display: none !important; }

/* ── Inputs ── */
.stTextInput input, .stSelectbox > div > div, .stMultiSelect > div > div {
    background: #18181B !important;
    border: 1px solid #3F3F46 !important;
    border-radius: 8px !important;
    color: #E4E4E7 !important;
    font-family: 'Geist', sans-serif !important;
}
.stTextInput input:focus { border-color: #10b981 !important; box-shadow: 0 0 0 1px #10b981 !important; }
.stTextInput label, .stSelectbox label, .stSlider label, .stMultiSelect label {
    color: #71717A !important; font-size: 11px !important;
    text-transform: uppercase !important; letter-spacing: 0.05em !important; font-weight: 600 !important;
}
div[data-baseweb="select"] > div { background: #18181B !important; border-color: #3F3F46 !important; }
[data-baseweb="option"] { background: #18181B !important; color: #E4E4E7 !important; }
[data-baseweb="option"]:hover { background: #27272A !important; }
.stSlider > div > div > div { background: #10b981 !important; }

/* ── Buttons ── */
.stButton > button {
    background: #10b981 !important; color: #022c22 !important; border: none !important;
    border-radius: 7px !important; font-family: 'Geist', sans-serif !important;
    font-size: 11px !important; font-weight: 700 !important;
    letter-spacing: 0.05em !important; text-transform: uppercase !important;
    padding: 9px 20px !important; transition: all 0.15s !important;
}
.stButton > button:hover { opacity: 0.88 !important; box-shadow: 0 0 18px rgba(16,185,129,0.28) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #09090B; }
::-webkit-scrollbar-thumb { background: #3F3F46; border-radius: 2px; }

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: #18181B !important; border: 1px solid #27272A !important;
    border-radius: 10px !important; padding: 18px !important;
}
[data-testid="stMetricLabel"] { color: #71717A !important; font-size: 11px !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; font-family: 'JetBrains Mono', monospace !important; }
[data-testid="stMetricValue"] { color: #E4E4E7 !important; font-size: 28px !important; font-weight: 800 !important; }
[data-testid="stMetricDelta"] { color: #10b981 !important; }

/* ── Success ── */
.stSuccess { background: rgba(16,185,129,0.1) !important; border: 1px solid rgba(16,185,129,0.3) !important; color: #4ade80 !important; border-radius: 8px !important; }
.stAlert { border-radius: 8px !important; }
</style>
""", unsafe_allow_html=True)

# ── API ────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def fetch(endpoint, params=None):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", params=params or {}, timeout=10)
        return r.json()
    except:
        return {}

# ── Helpers ───────────────────────────────────────────────────────────────────
BANK_COLORS = {
    "HBL": "#ef4444", "Habib Bank Limited": "#ef4444",
    "Meezan Bank": "#10b981", "UBL": "#f97316",
    "Bank Alfalah": "#3b82f6", "MCB": "#8b5cf6",
    "Standard Chartered": "#06b6d4", "Faysal Bank": "#f59e0b",
    "Askari Bank Limited": "#ec4899", "National Bank of Pakistan": "#84cc16",
    "Allied Bank": "#a78bfa",
}

def bchip(bank):
    c = BANK_COLORS.get(bank, "#71717a")
    b = bank[:14]
    return f'<span style="background:{c}1a;color:{c};border:1px solid {c}33;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;font-family:JetBrains Mono,monospace;text-transform:uppercase;">{b}</span>'

def card(html, border="#27272A", bg="#18181B", pad="18px"):
    st.markdown(f'<div style="background:{bg};border:1px solid {border};border-radius:10px;padding:{pad};margin-bottom:14px;">{html}</div>', unsafe_allow_html=True)

def sec(title, sub=""):
    st.markdown(f'<div style="font-size:15px;font-weight:700;color:#E4E4E7;margin:18px 0 4px;">{title}</div>{"<div style=font-size:12px;color:#71717A;margin-bottom:12px;>"+sub+"</div>" if sub else "<div style=margin-bottom:10px;></div>"}', unsafe_allow_html=True)

def bar_row(label, count, mx, note=""):
    pct = round(count/mx*100) if mx else 0
    n = note or f"{count:,}"
    st.markdown(f'''<div style="margin-bottom:11px;">
<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:3px;">
<span style="color:#E4E4E7;font-weight:600;">{label}</span>
<span style="color:#4ade80;font-family:JetBrains Mono,monospace;font-weight:700;font-size:12px;">{n}</span>
</div>
<div style="height:4px;background:#27272A;border-radius:999px;">
<div style="height:100%;width:{pct}%;background:#10b981;border-radius:999px;box-shadow:0 0 6px rgba(16,185,129,0.4);"></div>
</div></div>''', unsafe_allow_html=True)

def deal_table(deals, show_city=True):
    if not deals:
        st.markdown('<div style="text-align:center;padding:36px;color:#71717A;background:#18181B;border:1px solid #27272A;border-radius:10px;"><div style="font-size:28px;margin-bottom:8px;">🔍</div><div style="font-weight:600;">No deals found</div><div style="font-size:12px;margin-top:4px;">Try adjusting your filters</div></div>', unsafe_allow_html=True)
        return
    rows = ""
    for d in deals:
        name = (d.get("restaurant_name_clean") or d.get("restaurant_name") or "—")[:28]
        bank = d.get("bank") or "—"
        card_ = (d.get("card") or "")[:12]
        disc = d.get("discount_pct")
        city = (d.get("cities") or "PK")[:16]
        days = (d.get("valid_days") or "All Days")[:14]
        order = (d.get("order_type") or "—")[:12]
        dv = f'<span style="font-family:JetBrains Mono,monospace;font-size:15px;font-weight:700;color:#4ade80;">{disc:.0f}%</span>' if disc else "—"
        city_td = f'<td style="padding:10px 14px;font-size:12px;color:#71717A;border-bottom:1px solid #1f1f22;">{city}</td>' if show_city else ""
        rows += f'''<tr onmouseover="this.style.background='#1f1f22'" onmouseout="this.style.background=''" style="transition:background 0.1s;cursor:pointer;">
<td style="padding:10px 14px;font-weight:600;color:#E4E4E7;border-bottom:1px solid #1f1f22;">{name}</td>
<td style="padding:10px 14px;border-bottom:1px solid #1f1f22;">{bchip(bank)} <span style="font-size:10px;color:#71717A;margin-left:4px;">{card_}</span></td>
<td style="padding:10px 14px;border-bottom:1px solid #1f1f22;">{dv}</td>
{city_td}
<td style="padding:10px 14px;font-size:12px;color:#71717A;border-bottom:1px solid #1f1f22;">{days}</td>
<td style="padding:10px 14px;font-size:12px;color:#71717A;border-bottom:1px solid #1f1f22;">{order}</td>
</tr>'''
    city_th = '<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:#111113;border-bottom:1px solid #27272A;">City</th>' if show_city else ""
    st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;overflow:hidden;">
<table style="width:100%;border-collapse:collapse;font-size:13px;font-family:Geist,sans-serif;">
<thead><tr>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Restaurant</th>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Bank / Card</th>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Discount</th>
{city_th}
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Valid Days</th>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.07em;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Order Type</th>
</tr></thead>
<tbody>{rows}</tbody>
</table></div>''', unsafe_allow_html=True)

# ── Top Navigation ─────────────────────────────────────────────────────────────
st.markdown("""
<div style="display:flex;align-items:center;justify-content:space-between;padding:14px 0 16px;border-bottom:1px solid #27272A;margin-bottom:20px;">
    <div style="display:flex;align-items:center;gap:10px;">
        <div style="width:32px;height:32px;background:#10b981;border-radius:7px;display:flex;align-items:center;justify-content:center;font-size:16px;">🎯</div>
        <div style="font-size:18px;font-weight:800;color:#4ade80;font-family:Geist,sans-serif;">DealRadar</div>
        <div style="display:inline-flex;align-items:center;gap:5px;background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.2);border-radius:999px;padding:2px 8px;margin-left:6px;">
            <span style="width:6px;height:6px;background:#10b981;border-radius:50%;display:inline-block;"></span>
            <span style="font-size:10px;color:#4ade80;font-family:JetBrains Mono,monospace;text-transform:uppercase;letter-spacing:0.06em;font-weight:700;">Live</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

page = st.radio("Navigation", [
    "📊  Dashboard",
    "🔥  Best Deals",
    "🏦  Bank Intel",
    "🍽️  Resto Explorer",
    "🎯  Recommendations",
    "🤖  AI Assistant",
], label_visibility="collapsed", horizontal=True, key="nav")

st.markdown("<div style='margin-bottom:20px;'></div>", unsafe_allow_html=True)

# ── Topbar ─────────────────────────────────────────────────────────────────────
page_name = page.split("  ")[-1] if "  " in page else page
st.markdown(f'''<div style="display:flex;justify-content:space-between;align-items:center;padding:0 0 18px;border-bottom:1px solid #27272A;margin-bottom:22px;">
<div style="font-size:16px;font-weight:700;color:#4ade80;">{page_name}</div>
<div style="display:flex;align-items:center;gap:12px;">
<div style="background:#18181B;border:1px solid #27272A;border-radius:8px;padding:6px 14px;font-size:13px;color:#71717A;display:flex;align-items:center;gap:8px;">
<span>🔍</span><span>Search intel...</span>
<span style="font-size:10px;border:1px solid #3F3F46;padding:1px 5px;border-radius:3px;font-family:JetBrains Mono,monospace;color:#3F3F46;">⌘K</span>
</div>
<span style="color:#71717A;cursor:pointer;font-size:18px;">🔔</span>
<div style="width:28px;height:28px;background:#27272A;border-radius:50%;border:1px solid #3F3F46;display:flex;align-items:center;justify-content:center;font-size:13px;cursor:pointer;">👤</div>
</div></div>''', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if "Dashboard" in page:
    m = fetch("/api/metrics")
    banks = fetch("/api/banks").get("banks", [])
    top3 = fetch("/api/best-deals", {"limit": 3}).get("best_deals", [])

    # KPIs
    k1,k2,k3,k4,k5 = st.columns(5)
    with k1: st.metric("Total Deals", f"{m.get('total_deals',0):,}", "Live Feed")
    with k2: st.metric("Restaurants", f"{m.get('total_restaurants',0):,}", "Covered")
    with k3: st.metric("Partner Banks", str(m.get('total_banks',0)), "Active")
    with k4: st.metric("Avg Discount", f"{m.get('avg_discount_pct',0)}%", "Market Rate")
    with k5: st.metric("Best Discount", f"{int(m.get('max_discount_pct',0))}%", "Top Deal")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([6,4])
    with col1:
        sec("Top 8 Banks by Deal Count", "Live deal count distribution")
        if banks:
            mx = banks[0]["deal_count"]
            html = '<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;">'
            for b in banks[:8]:
                avg = float(b.get("avg_discount") or 0)
                bar_row(b["bank"], b["deal_count"], mx, f"{b['deal_count']:,} · {avg:.1f}%")
            st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        sec("City Distribution", "Deals across Pakistan")
        cities = [("Lahore",2179,"#10b981"),("Karachi",1933,"#4ade80"),("Islamabad",756,"#6ee7b7"),("Faisalabad",8,"#34d399")]
        total_c = sum(c[1] for c in cities)
        html = '<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;">'
        for city,cnt,c in cities:
            pct = round(cnt/total_c*100)
            html += f'''<div style="display:flex;align-items:center;gap:10px;margin-bottom:13px;">
<div style="width:9px;height:9px;border-radius:50%;background:{c};box-shadow:0 0 5px {c};flex-shrink:0;"></div>
<div style="flex:1;">
<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:3px;">
<span style="color:#E4E4E7;font-weight:600;">{city}</span>
<span style="color:{c};font-family:JetBrains Mono,monospace;font-weight:700;font-size:12px;">{cnt:,}</span>
</div>
<div style="height:3px;background:#27272A;border-radius:999px;">
<div style="height:100%;width:{pct}%;background:{c};border-radius:999px;"></div>
</div></div>
<span style="font-size:10px;color:#71717A;font-family:JetBrains Mono,monospace;width:26px;text-align:right;">{pct}%</span>
</div>'''
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    # Insight cards
    st.markdown("<br>", unsafe_allow_html=True)
    sec("Key Insights")
    i1,i2,i3,i4 = st.columns(4)
    top_bank = banks[0]["bank"] if banks else "N/A"
    for col,icon,lbl,val in [(i1,"🏆","Most Active Bank",top_bank),(i2,"📍","Top City","Lahore"),(i3,"📉","Avg Saving",f"{m.get('avg_discount_pct',0)}% off"),(i4,"🔄","Auto Update","Daily 8 AM")]:
        with col:
            st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:14px;display:flex;align-items:center;gap:10px;">
<div style="width:34px;height:34px;background:rgba(16,185,129,0.08);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:16px;">{icon}</div>
<div><div style="font-size:10px;color:#71717A;text-transform:uppercase;letter-spacing:0.06em;font-family:JetBrains Mono,monospace;">{lbl}</div>
<div style="font-size:14px;font-weight:700;color:#E4E4E7;margin-top:2px;">{val}</div></div></div>''', unsafe_allow_html=True)

    # Top deals
    st.markdown("<br>", unsafe_allow_html=True)
    sec("✨ Recommended For You", "Top deals right now")
    if top3:
        rc = st.columns(3)
        emojis = ["🍔","🍕","🥩"]
        for i,d in enumerate(top3):
            name = (d.get("restaurant_name_clean") or d.get("restaurant_name","?"))[:24]
            bank = d.get("bank","?")
            disc = int(d.get("discount_pct",0))
            city = (d.get("cities") or "")[:20]
            with rc[i]:
                st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:12px;overflow:hidden;transition:border-color 0.2s;" onmouseover="this.style.borderColor='rgba(16,185,129,0.4)'" onmouseout="this.style.borderColor='#27272A'">
<div style="height:100px;background:linear-gradient(135deg,#1a1a1a,#0d1f15);display:flex;align-items:center;justify-content:center;font-size:42px;position:relative;">
<span>{emojis[i]}</span>
<span style="position:absolute;top:10px;left:10px;background:#10b981;color:#022c22;padding:3px 10px;border-radius:999px;font-size:10px;font-weight:800;">{disc}% OFF</span>
<span style="position:absolute;bottom:10px;left:10px;background:rgba(0,0,0,0.6);backdrop-filter:blur(6px);border:1px solid rgba(255,255,255,0.1);padding:3px 8px;border-radius:4px;font-size:10px;font-weight:700;color:#fff;font-family:JetBrains Mono,monospace;">{bank[:12].upper()}</span>
</div>
<div style="padding:12px;">
<div style="font-size:14px;font-weight:700;color:#E4E4E7;margin-bottom:3px;">{name}</div>
<div style="font-size:12px;color:#71717A;margin-bottom:10px;">{city}</div>
<div style="display:flex;justify-content:space-between;align-items:center;">
<span style="font-size:11px;color:#71717A;font-family:JetBrains Mono,monospace;">All Days</span>
<span style="background:#10b981;color:#022c22;padding:3px 10px;border-radius:5px;font-size:10px;font-weight:700;cursor:pointer;">REDEEM</span>
</div></div></div>''', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — BEST DEALS
# ══════════════════════════════════════════════════════════════════════════════
elif "Best Deals" in page:
    banks_data = fetch("/api/banks").get("banks", [])

    with st.container():
        st.markdown('<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:16px 20px;margin-bottom:18px;">', unsafe_allow_html=True)
        f1,f2,f3,f4,f5 = st.columns([2,2,2,2,1])
        with f1: city = st.selectbox("🏙️ City", ["All Pakistan","Lahore","Karachi","Islamabad","Faisalabad"])
        with f2: bank = st.selectbox("🏦 Bank", ["All Banks"]+[b["bank"] for b in banks_data[:20]])
        with f3: card_t = st.selectbox("💳 Card Type", ["All Cards","Credit","Debit"])
        with f4: min_d = st.slider("📉 Min Discount %", 0, 60, 10)
        with f5:
            st.markdown("<div style='margin-top:22px;'>", unsafe_allow_html=True)
            apply = st.button("Apply")
        st.markdown("</div>", unsafe_allow_html=True)

    params = {"limit": 50}
    if city != "All Pakistan": params["city"] = city
    if bank != "All Banks": params["bank"] = bank
    if card_t != "All Cards": params["card_type"] = card_t
    deals = fetch("/api/best-deals", params).get("best_deals", [])
    deals = [d for d in deals if (d.get("discount_pct") or 0) >= min_d]

    # Featured banner
    if deals:
        top = deals[0]
        tname = (top.get("restaurant_name_clean") or top.get("restaurant_name","?"))[:26]
        tdisc = int(top.get("discount_pct",0))
        tbank = top.get("bank","?")
        tcity = (top.get("cities","Pakistan"))[:28]
        st.markdown(f'''<div style="position:relative;overflow:hidden;border-radius:12px;border:1px solid #3F3F46;height:160px;margin-bottom:18px;background:linear-gradient(135deg,#0d1f15,#091209);display:flex;align-items:center;padding:28px;">
<div style="position:absolute;inset:0;background:linear-gradient(to right,rgba(0,0,0,0.85),rgba(0,0,0,0.3));"></div>
<div style="position:relative;z-index:1;flex:1;">
<div style="display:inline-flex;align-items:center;gap:8px;margin-bottom:8px;">
<span style="background:#10b981;color:#022c22;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;font-family:JetBrains Mono,monospace;">DEAL OF THE DAY</span>
<span style="font-size:10px;color:#4ade80;font-family:JetBrains Mono,monospace;display:flex;align-items:center;gap:4px;">● LIVE</span>
</div>
<div style="font-size:24px;font-weight:800;color:#fff;">{tdisc}% Off at {tname}</div>
<div style="font-size:13px;color:#A1A1AA;margin-top:6px;">via {tbank} · {tcity}</div>
</div>
<div style="font-family:JetBrains Mono,monospace;font-size:72px;font-weight:800;color:#10b981;opacity:0.1;position:absolute;right:24px;">{tdisc}%</div>
</div>''', unsafe_allow_html=True)

    col_main, col_side = st.columns([7,3])
    with col_main:
        sec(f"Verified Discounts", f"{len(deals)} results")
        deal_table(deals)
    with col_side:
        sec("✨ Similar Deals")
        sim = fetch("/api/best-deals", {"limit":4}).get("best_deals",[])
        for d in sim:
            name = (d.get("restaurant_name_clean") or d.get("restaurant_name","?"))[:20]
            disc = int(d.get("discount_pct",0))
            bnk = d.get("bank","?")[:14]
            st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:8px;padding:11px;margin-bottom:7px;display:flex;gap:9px;align-items:center;">
<div style="width:36px;height:36px;background:rgba(16,185,129,0.07);border-radius:7px;display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0;">🍽️</div>
<div style="flex:1;min-width:0;">
<div style="font-weight:600;font-size:12px;color:#E4E4E7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{name}</div>
<div style="font-size:11px;color:#71717A;margin-top:1px;">{bnk}</div>
</div>
<div style="font-family:JetBrains Mono,monospace;font-size:14px;font-weight:700;color:#4ade80;flex-shrink:0;">{disc}%</div>
</div>''', unsafe_allow_html=True)

        savings = min_d * 350
        st.markdown(f'''<div style="background:rgba(16,185,129,0.07);border:1px solid rgba(16,185,129,0.18);border-radius:10px;padding:14px;margin-top:12px;">
<div style="font-size:10px;color:#4ade80;font-family:JetBrains Mono,monospace;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;">Projected Savings</div>
<div style="font-size:26px;font-weight:800;color:#fff;">PKR {savings:,}</div>
<div style="font-size:12px;color:#71717A;margin-top:3px;">Based on {min_d}%+ filters</div>
</div>''', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — BANK INTEL
# ══════════════════════════════════════════════════════════════════════════════
elif "Bank Intel" in page:
    banks = fetch("/api/banks").get("banks", [])

    col1, col2 = st.columns([7,3])
    with col1:
        sec("Market Share Matrix", "Live deal count distribution")
        if banks:
            mx = banks[0]["deal_count"]
            html = '<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;">'
            # vertical bars
            html += '<div style="display:flex;align-items:flex-end;justify-content:space-between;height:120px;gap:5px;margin-bottom:14px;">'
            for b in banks[:10]:
                pct = round(b["deal_count"]/mx*100)
                html += f'''<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:3px;" title="{b["bank"]}: {b["deal_count"]}">
<div style="font-size:8px;color:#4ade80;font-family:JetBrains Mono,monospace;font-weight:700;">{b["deal_count"]}</div>
<div style="width:100%;background:rgba(16,185,129,0.15);border-radius:3px 3px 0 0;height:{pct}%;min-height:3px;transition:background 0.2s;" onmouseover="this.style.background='rgba(16,185,129,0.4)'" onmouseout="this.style.background='rgba(16,185,129,0.15)'"></div>
<div style="font-size:7px;color:#71717A;font-family:JetBrains Mono,monospace;transform:rotate(-25deg);white-space:nowrap;">{b["bank"][:7]}</div>
</div>'''
            html += '</div><div style="border-top:1px solid #27272A;padding-top:12px;">'
            for b in banks[:8]:
                avg = float(b.get("avg_discount") or 0)
                bar_row(b["bank"], b["deal_count"], mx, f"{b['deal_count']:,} · {avg:.1f}%")
            html += "</div></div>"
            st.markdown(html, unsafe_allow_html=True)

    with col2:
        sec("🏆 Performance Leaders")
        medals = ["🥇","🥈","🥉","4️⃣","5️⃣","6️⃣"]
        html = '<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:16px;">'
        for i,b in enumerate(banks[:6]):
            avg = float(b.get("avg_discount") or 0)
            bg = "rgba(16,185,129,0.07)" if i==0 else "transparent"
            border = "rgba(16,185,129,0.2)" if i==0 else "rgba(255,255,255,0.04)"
            html += f'''<div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:7px;margin-bottom:5px;background:{bg};border:1px solid {border};">
<span style="font-size:16px;">{medals[i]}</span>
<div style="min-width:0;"><div style="font-size:13px;font-weight:600;color:#E4E4E7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{b["bank"]}</div>
<div style="font-size:11px;color:#4ade80;font-family:JetBrains Mono,monospace;">{b["deal_count"]} deals · {avg:.1f}%</div></div>
</div>'''
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    sec("Global Comparison Table")
    if banks:
        mx = banks[0]["deal_count"]
        rows = ""
        for b in banks:
            avg = float(b.get("avg_discount") or 0)
            pct = round(b["deal_count"]/mx*100)
            rows += f'''<tr onmouseover="this.style.background='#1f1f22'" onmouseout="this.style.background=''" style="transition:background 0.1s;cursor:pointer;">
<td style="padding:10px 14px;font-weight:600;color:#E4E4E7;border-bottom:1px solid #1f1f22;">{b["bank"]}</td>
<td style="padding:10px 14px;font-family:JetBrains Mono,monospace;border-bottom:1px solid #1f1f22;">{b["deal_count"]:,}</td>
<td style="padding:10px 14px;font-family:JetBrains Mono,monospace;font-weight:700;color:#4ade80;border-bottom:1px solid #1f1f22;">{avg:.1f}%</td>
<td style="padding:10px 14px;border-bottom:1px solid #1f1f22;"><div style="width:80px;height:4px;background:#27272A;border-radius:999px;"><div style="height:100%;width:{pct}%;background:#10b981;border-radius:999px;"></div></div></td>
</tr>'''
        st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;overflow:hidden;">
<div style="padding:9px 14px;background:#111113;border-bottom:1px solid #27272A;display:flex;justify-content:space-between;">
<span style="font-size:10px;color:#71717A;font-family:JetBrains Mono,monospace;text-transform:uppercase;letter-spacing:0.07em;">GLOBAL COMPARISON</span>
<span style="font-size:10px;color:#4ade80;font-family:JetBrains Mono,monospace;">● Live Feed</span>
</div>
<table style="width:100%;border-collapse:collapse;font-size:13px;">
<thead><tr>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Bank</th>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Deals</th>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Avg Discount</th>
<th style="padding:9px 14px;font-family:JetBrains Mono,monospace;font-size:10px;color:#71717A;text-transform:uppercase;text-align:left;background:#111113;border-bottom:1px solid #27272A;">Market Share</th>
</tr></thead>
<tbody>{rows}</tbody>
</table></div>''', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — RESTO EXPLORER
# ══════════════════════════════════════════════════════════════════════════════
elif "Resto Explorer" in page:
    st.markdown('''<div style="text-align:center;padding:20px 0 16px;">
<div style="font-size:28px;font-weight:800;color:#E4E4E7;margin-bottom:5px;">Discover the Best <span style="color:#4ade80;">Culinary Deals</span></div>
<div style="font-size:13px;color:#71717A;margin-bottom:16px;">Search 1,300+ restaurants with verified bank deals across Pakistan</div>
</div>''', unsafe_allow_html=True)

    search = st.text_input("", placeholder="🔍  Search restaurants... (KFC, Pizza Hut, Bar.B.Q Tonight...)")

    # Trending chips
    st.markdown('''<div style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:16px;justify-content:center;">
<span style="padding:3px 12px;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.3);color:#4ade80;border-radius:999px;font-size:11px;font-weight:600;">KFC</span>
<span style="padding:3px 12px;background:#18181B;border:1px solid #27272A;color:#A1A1AA;border-radius:999px;font-size:11px;">Pizza Hut</span>
<span style="padding:3px 12px;background:#18181B;border:1px solid #27272A;color:#A1A1AA;border-radius:999px;font-size:11px;">Bar.B.Q Tonight</span>
<span style="padding:3px 12px;background:#18181B;border:1px solid #27272A;color:#A1A1AA;border-radius:999px;font-size:11px;">Hardees</span>
<span style="padding:3px 12px;background:#18181B;border:1px solid #27272A;color:#A1A1AA;border-radius:999px;font-size:11px;">Meezan Deals</span>
</div>''', unsafe_allow_html=True)

    if search:
        deals = fetch("/api/deals", {"restaurant": search, "limit": 200}).get("deals", [])
        deals = [d for d in deals if d.get("bank") and d.get("bank") not in ["","—","unknown"]]

        if deals:
            name = deals[0].get("restaurant_name_clean") or deals[0].get("restaurant_name") or search
            best = max((d.get("discount_pct") or 0) for d in deals)
            bank_list = list(dict.fromkeys(d.get("bank","") for d in deals if d.get("bank")))

            st.markdown(f'''<div style="background:rgba(16,185,129,0.05);border:1px solid rgba(16,185,129,0.18);border-radius:12px;padding:18px 22px;margin-bottom:16px;display:flex;justify-content:space-between;align-items:center;">
<div>
<div style="font-size:22px;font-weight:800;color:#fff;margin-bottom:5px;">{name}</div>
<div style="display:flex;gap:14px;margin-bottom:8px;">
<span style="color:#4ade80;font-size:12px;font-family:JetBrains Mono,monospace;font-weight:700;">{len(deals)} deals</span>
<span style="color:#4ade80;font-size:12px;font-family:JetBrains Mono,monospace;font-weight:700;">Best: {best:.0f}% off</span>
<span style="color:#4ade80;font-size:12px;font-family:JetBrains Mono,monospace;font-weight:700;">{len(bank_list)} banks</span>
</div>
<div>{"".join(bchip(b)+" " for b in bank_list[:5])}</div>
</div>
<div style="font-family:JetBrains Mono,monospace;font-size:52px;font-weight:800;color:#10b981;opacity:0.4;">{best:.0f}%</div>
</div>''', unsafe_allow_html=True)

            deal_table(deals, show_city=False)
        else:
            st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:12px;padding:50px;text-align:center;">
<div style="font-size:32px;margin-bottom:10px;">🔍</div>
<div style="font-size:18px;font-weight:700;color:#E4E4E7;">No results for "{search}"</div>
<div style="color:#71717A;margin-top:7px;">Try: KFC, Pizza Hut, Bar.B.Q Tonight, Kolachi</div>
</div>''', unsafe_allow_html=True)
    else:
        rests = fetch("/api/restaurants").get("restaurants", [])
        rests = [r for r in rests if r.get("restaurant_name_clean","").lower() not in ["unknown",""]]
        sec(f"Verified Partners", f"{len(rests)} Found")
        cols = st.columns(3)
        emojis = ["🍔","🍕","🥩","🍜","☕","🥗","🍱","🌮","🍣","🥘","🍲","🥞"]
        for i,r in enumerate(rests[:12]):
            best = int(r["best_discount"]) if r.get("best_discount") else 0
            name = r["restaurant_name_clean"]
            with cols[i%3]:
                st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:12px;overflow:hidden;margin-bottom:8px;">
<div style="height:90px;background:linear-gradient(135deg,#1a1a1a,#0d1a10);display:flex;align-items:center;justify-content:center;font-size:38px;position:relative;">
<span>{emojis[i%12]}</span>
<span style="position:absolute;top:7px;left:7px;background:#10b981;color:#022c22;padding:2px 8px;border-radius:999px;font-size:9px;font-weight:800;">{""+str(best)+"% OFF" if best else "DEALS"}</span>
<span style="position:absolute;top:7px;right:7px;background:rgba(0,0,0,0.5);color:#A1A1AA;padding:2px 7px;border-radius:999px;font-size:9px;font-family:JetBrains Mono,monospace;">{r["deal_count"]} DEALS</span>
</div>
<div style="padding:10px 12px;">
<div style="font-size:13px;font-weight:700;color:#E4E4E7;margin-bottom:7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{name[:26]}</div>
</div></div>''', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════
elif "Recommendations" in page:
    st.markdown('<div style="font-size:26px;font-weight:800;color:#E4E4E7;margin-bottom:5px;">Personalized Deal Finder</div><div style="font-size:13px;color:#71717A;margin-bottom:20px;">Configure your preferences to unlock hyper-relevant discounts.</div>', unsafe_allow_html=True)

    banks_data = fetch("/api/banks").get("banks", [])

    with st.container():
        st.markdown('<div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:22px;max-width:680px;">', unsafe_allow_html=True)

        st.markdown('<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;"><div style="width:26px;height:26px;border-radius:50%;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.25);color:#4ade80;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:11px;font-family:JetBrains Mono,monospace;">01</div><div style="font-size:15px;font-weight:700;color:#E4E4E7;">Select Your Bank</div></div>', unsafe_allow_html=True)
        sel_bank = st.selectbox("Bank", [b["bank"] for b in banks_data[:10]], label_visibility="collapsed", key="rec_bank")

        st.markdown('<div style="height:1px;background:#27272A;margin:16px 0;"></div>', unsafe_allow_html=True)
        st.markdown('<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;"><div style="width:26px;height:26px;border-radius:50%;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.25);color:#4ade80;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:11px;font-family:JetBrains Mono,monospace;">02</div><div style="font-size:15px;font-weight:700;color:#E4E4E7;">Select Your City</div></div>', unsafe_allow_html=True)
        sel_city = st.selectbox("City", ["Lahore","Karachi","Islamabad","Faisalabad"], label_visibility="collapsed", key="rec_city")

        st.markdown('<div style="height:1px;background:#27272A;margin:16px 0;"></div>', unsafe_allow_html=True)
        st.markdown('<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;"><div style="width:26px;height:26px;border-radius:50%;background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.25);color:#4ade80;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:11px;font-family:JetBrains Mono,monospace;">03</div><div style="font-size:15px;font-weight:700;color:#E4E4E7;">Minimum Discount %</div></div>', unsafe_allow_html=True)
        sel_disc = st.slider("Discount", 10, 50, 20, label_visibility="collapsed")

        st.markdown("</div>", unsafe_allow_html=True)

    find = st.button("🎯  Find My Deals", use_container_width=False)

    if find:
        deals = fetch("/api/best-deals", {"limit":10,"bank":sel_bank,"city":sel_city}).get("best_deals",[])
        deals = [d for d in deals if (d.get("discount_pct") or 0) >= sel_disc]

        st.markdown(f'<div style="font-size:10px;color:#4ade80;font-family:JetBrains Mono,monospace;text-transform:uppercase;letter-spacing:0.08em;margin:18px 0 4px;">Intelligence Report</div><div style="font-size:17px;font-weight:700;color:#E4E4E7;margin-bottom:14px;">Top {len(deals)} Matches for {sel_bank} in {sel_city}</div>', unsafe_allow_html=True)

        if deals:
            rc = st.columns(2)
            for i,d in enumerate(deals[:8]):
                name = (d.get("restaurant_name_clean") or d.get("restaurant_name","?"))[:24]
                disc = int(d.get("discount_pct",0))
                bnk = d.get("bank","?")[:14]
                with rc[i%2]:
                    st.markdown(f'''<div style="background:#18181B;border:1px solid #27272A;border-radius:11px;padding:14px;margin-bottom:10px;display:flex;gap:12px;align-items:center;">
<div style="width:48px;height:48px;background:rgba(16,185,129,0.07);border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:22px;flex-shrink:0;">🍽️</div>
<div style="flex:1;min-width:0;">
<div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:4px;">
<span style="background:rgba(16,185,129,0.1);color:#4ade80;padding:2px 6px;border-radius:4px;font-size:10px;font-weight:700;font-family:JetBrains Mono,monospace;">{bnk}</span>
<span style="font-family:JetBrains Mono,monospace;font-size:20px;font-weight:700;color:#4ade80;">{disc}%</span>
</div>
<div style="font-weight:700;font-size:13px;color:#E4E4E7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{name}</div>
</div></div>''', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align:center;padding:30px;color:#71717A;background:#18181B;border:1px solid #27272A;border-radius:10px;"><div style="font-size:26px;margin-bottom:8px;">😔</div><div style="font-weight:600;color:#E4E4E7;">No deals found</div><div style="font-size:12px;margin-top:5px;">Try lowering discount % or changing city</div></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — AI ASSISTANT
# ══════════════════════════════════════════════════════════════════════════════
elif "AI Assistant" in page:
    CHAT_URL = "https://dearradar.app.n8n.cloud/webhook/569977c1-9728-4c1c-b793-9ebc6839a2be/chat"

    st.markdown(f"""
    <div style="text-align:center;padding:40px 0 30px;">
        <div style="width:70px;height:70px;background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.25);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:30px;margin:0 auto 16px;">🤖</div>
        <div style="font-size:24px;font-weight:800;color:#E4E4E7;margin-bottom:8px;">RadarBot</div>
        <div style="color:#71717A;font-size:13px;max-width:420px;margin:0 auto 28px;line-height:1.7;">
            Pakistan's real-time restaurant discount intelligence.<br>
            Powered by <span style="color:#4ade80;font-weight:600;">Groq Llama 3.3</span> via 
            <span style="color:#4ade80;font-weight:600;">n8n AI Agent</span>
        </div>
        <a href="{CHAT_URL}" target="_blank" style="background:#10b981;color:#022c22;padding:16px 36px;border-radius:9px;text-decoration:none;font-weight:700;font-size:15px;letter-spacing:0.04em;display:inline-block;box-shadow:0 0 20px rgba(16,185,129,0.25);">
            🤖 &nbsp; Launch RadarBot
        </a>
        <div style="font-size:11px;color:#71717A;margin-top:10px;font-family:JetBrains Mono,monospace;">Opens in new tab · Available 24/7</div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;max-width:680px;margin:0 auto 24px;">
        <div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;text-align:center;">
            <div style="font-size:26px;margin-bottom:8px;">🏦</div>
            <div style="font-size:13px;font-weight:600;color:#E4E4E7;margin-bottom:4px;">Bank Deals</div>
            <div style="font-size:12px;color:#71717A;">Ask about any bank's best restaurant discounts</div>
        </div>
        <div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;text-align:center;">
            <div style="font-size:26px;margin-bottom:8px;">🍽️</div>
            <div style="font-size:13px;font-weight:600;color:#E4E4E7;margin-bottom:4px;">Restaurant Intel</div>
            <div style="font-size:12px;color:#71717A;">Find deals at your favourite restaurants</div>
        </div>
        <div style="background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;text-align:center;">
            <div style="font-size:26px;margin-bottom:8px;">📍</div>
            <div style="font-size:13px;font-weight:600;color:#E4E4E7;margin-bottom:4px;">City Offers</div>
            <div style="font-size:12px;color:#71717A;">Top deals in Lahore, Karachi, Islamabad</div>
        </div>
    </div>

    <div style="max-width:680px;margin:0 auto;background:rgba(16,185,129,0.04);border:1px solid rgba(16,185,129,0.12);border-radius:10px;padding:16px;">
        <div style="font-size:10px;color:#4ade80;font-family:JetBrains Mono,monospace;text-transform:uppercase;letter-spacing:0.07em;margin-bottom:10px;">💬 Try asking:</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <span style="background:#18181B;border:1px solid #27272A;color:#A1A1AA;padding:5px 12px;border-radius:999px;font-size:12px;">Best HBL deals in Lahore?</span>
            <span style="background:#18181B;border:1px solid #27272A;color:#A1A1AA;padding:5px 12px;border-radius:999px;font-size:12px;">KFC discounts today?</span>
            <span style="background:#18181B;border:1px solid #27272A;color:#A1A1AA;padding:5px 12px;border-radius:999px;font-size:12px;">Meezan Bank Karachi deals?</span>
            <span style="background:#18181B;border:1px solid #27272A;color:#A1A1AA;padding:5px 12px;border-radius:999px;font-size:12px;">30%+ discount restaurants?</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

