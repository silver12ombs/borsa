import json, urllib.request, re, os
from datetime import datetime

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

def fetch_text(url):
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode('utf-8', errors='ignore')
    except:
        return ""

old_data = {}
if os.path.exists("data.json"):
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            old_data = json.load(f)
    except:
        pass

# ١. یەدەگی زێڕ
reserves_list = old_data.get("reserves", [
    ["ئەمریکا", 8133, 8133, "2026-09"], ["ئەڵمانیا", 3349, 3349, "2026-09"],
    ["ئیتاڵیا", 2452, 2452, "2026-06"], ["فەڕەنسا", 2437, 2437, "2026-06"],
    ["چین", 2410, 2346, "2026-09"], ["ڕووسیا", 2264, 2283, "2026-09"],
    ["سویسرا", 1040, 1040, "2026-06"], ["هیندستان", 881, 881, "2026-09"],
    ["ژاپۆن", 846, 846, "2026-09"], ["پۆڵەندا", 673, 632, "2026-09"],
    ["تورکیا", 532, 531, "2026-09"], ["سعودیە", 323, 323, "2026-06"],
    ["عێراق", 176, 176, "2026-06"], ["ئیمارات", 74.51, 73.52, "2026-06"]
])

# ٢. ڕێژەی سووی ئەمریکا
fed_rate = "4.00% - 4.25%"
rate_html = fetch_text("https://tradingeconomics.com")
m_rate = re.search(r'(\d+\.\d+)\s*percent', rate_html)
if m_rate:
    val = float(m_rate.group(1))
    fed_rate = f"{val-0.25:.2f}% - {val:.2f}%"

# ٣. کۆگاکان
def extract_num(pattern, text, default):
    m = re.search(pattern, text)
    return float(m.group(1).replace(',', '')) if m else default

shfe_s_t = round(extract_num(r'([\d,]+)\s*kg', fetch_text("https://metalcharts.org"), 1316700) / 1000, 1)
shfe_g_t = round(extract_num(r'([\d,]+)\s*kg', fetch_text("https://metalcharts.org"), 119860) / 1000, 2)
comex_s_t = round(extract_num(r'hold\s*<strong>([\d.]+)\s*million', fetch_text("https://metalcharts.org"), 279.4) * 31.1035, 1)
comex_g_t = round(extract_num(r'hold\s*<strong>([\d.]+)\s*million', fetch_text("https://metalcharts.org"), 21.7) * 31.1035, 1)

lbma_html = fetch_text("https://lbma.org.uk")
lbma_g_t = extract_num(r'gold held in London vaults was\s*([\d,]+)\s*tonnes', lbma_html, 9771.0)
lbma_s_t = extract_num(r'were also\s*([\d,]+)\s*tonnes of silver', lbma_html, 27992.0)

today_str = datetime.utcnow().strftime("%m-%d")
default_hist = {
    "labels": ["10-01", "11-01", "12-01", "12-15", "12-31", today_str],
    "shfe_g": [115.2, 117.4, 118.9, 119.86, 119.86, shfe_g_t],
    "shfe_s": [1410.5, 1385.0, 1360.2, 1342.5, 1316.7, shfe_s_t],
    "comex_g": [720.4, 712.0, 705.3, 697.7, 674.9, comex_g_t],
    "comex_s": [8450.0, 8510.2, 8590.5, 8637.4, 8690.3, comex_s_t],
    "lbma_g": [9580, 9620, 9693, 9730, 9771, lbma_g_t],
    "lbma_s": [29400, 29150, 28887, 28400, 27992, lbma_s_t],
    "res_labels": ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"],
    "res_buy": [68.5, 82.0, 94.2, 75.0, 98.4, 106.99],
    "res_sell": [12.0, 24.5, 15.0, 31.2, 14.0, 19.0]
}
hist = old_data.get("history", default_hist)
hist["shfe_g"][-1] = shfe_g_t; hist["shfe_s"][-1] = shfe_s_t
hist["comex_g"][-1] = comex_g_t; hist["comex_s"][-1] = comex_s_t
hist["lbma_g"][-1] = lbma_g_t; hist["lbma_s"][-1] = lbma_s_t

# ٤. ڕاکێشانی نرخەکانی تەلەگرام + بەیار گۆڵد (زێڕەکان و ئۆنسە)
local = old_data.get("local", {
    "erbil": "168,650", "baghdad": "168,400",
    "suli_sell": "168,650", "suli_buy": "168,600",
    "silver_sell": "1,397", "silver_buy": "1,395",
    "lira_sell": "773", "lira_buy": "771",
    "g22": "908,807", "g21": "867,497", "g18": "743,569", "g14": "578,331",
    "bg_gold_oz": "3,576.32", "bg_silver_oz": "42.27"
})

tg_erbil = re.sub(r'<[^>]+>', ' ', fetch_text("https://t.me"))
m_erb = re.findall(r'هەولێر\s*([\d,]{6,7})', tg_erbil)
if m_erb: local["erbil"] = m_erb[-1]
m_bag = re.findall(r'بغداد\s*([\d,]{6,7})', tg_erbil)
if m_bag: local["baghdad"] = m_bag[-1]

tg_suli = re.sub(r'<[^>]+>', ' ', fetch_text("https://t.me"))
m_suli = re.findall(r'([\d,]{6,7})\s*ع[ـ\s]*رض\s*([\d,]{6,7})\s*طل[ـ\s]*ب\s*پێنجی', tg_suli)
if m_suli:
    local["suli_sell"] = m_suli[-1][0]
    local["suli_buy"] = m_suli[-1][1]

m_sil_s = re.findall(r'زیو.*?فرۆشتن\s*([\d,]{3,5})', tg_suli, re.S)
if m_sil_s: local["silver_sell"] = m_sil_s[-1]
m_sil_b = re.findall(r'زیو.*?[كک]ڕین\s*([\d,]{3,5})', tg_suli, re.S)
if m_sil_b: local["silver_buy"] = m_sil_b[-1]

m_lir_s = re.findall(r'لیرە.*?فرۆشتن\s*([\d,]{3,4})', tg_suli, re.S)
if m_lir_s: local["lira_sell"] = m_lir_s[-1]
m_lir_b = re.findall(r'لیرە.*?[كک]ڕین\s*([\d,]{3,4})', tg_suli, re.S)
if m_lir_b: local["lira_buy"] = m_lir_b[-1]

# ڕاکێشانی عەیارەکانی زێڕ و ئۆنسەی زێڕ و زیو لە Bayar Gold
bg_html = re.sub(r'<[^>]+>', ' ', fetch_text("https://bayargolds.com"))
for k, key in [("22K Gold", "g22"), ("21K Gold", "g21"), ("18K Gold", "g18"), ("14K Gold", "g14")]:
    m_g = re.search(rf'{k}.*?([\d,]{{6,7}})', bg_html, re.S)
    if m_g: local[key] = m_g.group(1)

m_goz = re.search(r'ئۆنسە.*?([\d,]+\.\d{2})\s*دۆلار', bg_html, re.S)
if m_goz: local["bg_gold_oz"] = m_goz.group(1)

m_soz = re.search(r'ئۆنسەی زیو.*?([\d,]+\.\d{2})\s*دۆلار', bg_html, re.S)
if m_soz: local["bg_silver_oz"] = m_soz.group(1)

# ٥. مارکێت کەپ (بەکارهێنانی ئۆنسەکەی بەیار گۆڵد یان CoinGecko)
gold_price = float(local["bg_gold_oz"].replace(',', ''))
silver_price = float(local["bg_silver_oz"].replace(',', ''))
try:
    cg = json.loads(fetch_text("https://coingecko.com"))
    if not m_goz: gold_price = cg.get("pax-gold", {}).get("usd", gold_price)
    if not m_soz: silver_price = cg.get("kinesis-silver", {}).get("usd", silver_price)
except:
    pass

output = {
    "updated": datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
    "reserves": reserves_list,
    "rates": {"current": fed_rate, "hike": "87.0%", "hold": "12.0%", "cut": "1.0%"},
    "vaults": {
        "shfe_g": shfe_g_t, "shfe_g_prev": hist["shfe_g"][-2],
        "shfe_s": shfe_s_t, "shfe_s_prev": hist["shfe_s"][-2],
        "comex_g": comex_g_t, "comex_g_prev": hist["comex_g"][-2],
        "comex_s": comex_s_t, "comex_s_prev": hist["comex_s"][-2],
        "lbma_g": lbma_g_t, "lbma_g_prev": hist["lbma_g"][-2],
        "lbma_s": lbma_s_t, "lbma_s_prev": hist["lbma_s"][-2]
    },
    "history": hist,
    "marketcap": {
        "gold_price": f"${gold_price:,.2f}",
        "gold_cap": f"${(gold_price * 6715455039) / 1e12:.2f} تریلیۆن",
        "silver_price": f"${silver_price:,.2f}",
        "silver_cap": f"${(silver_price * 56295957242) / 1e12:.2f} تریلیۆن"
    },
    "local": local
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
