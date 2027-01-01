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

# ١. یەدەگی زێڕی وڵاتان
reserves_list = old_data.get("reserves", [
    ["ئەمریکا", 8133, 8133, "2026-09"], ["ئەڵمانیا", 3349, 3349, "2026-09"],
    ["ئیتاڵیا", 2452, 2452, "2026-06"], ["فەڕەنسا", 2437, 2437, "2026-06"],
    ["چین", 2410, 2346, "2026-09"], ["ڕووسیا", 2264, 2283, "2026-09"],
    ["سویسرا", 1040, 1040, "2026-06"], ["هیندستان", 881, 881, "2026-09"],
    ["ژاپۆن", 846, 846, "2026-09"], ["پۆڵەندا", 673, 632, "2026-09"],
    ["تورکیا", 532, 531, "2026-09"], ["سعودیە", 323, 323, "2026-06"],
    ["عێراق", 176, 176, "2026-06"], ["ئیمارات", 74.51, 73.52, "2026-06"]
])

te_html = fetch_text("https://tradingeconomics.com")
if te_html:
    country_map = {
        "الولايات المتحدة": "ئەمریکا", "ألمانيا": "ئەڵمانیا", "إيطاليا": "ئیتاڵیا",
        "فرنسا": "فەڕەنسا", "الصين": "چین", "روسيا": "ڕووسیا", "سويسرا": "سویسرا",
        "الهند": "هیندستان", "اليابان": "ژاپۆن", "بولندا": "پۆڵەندا", "تركيا": "تورکیا",
        "المملكة العربية السعودية": "سعودیە", "العراق": "عێراق", "الإمارات العربية المتحدة": "ئیمارات",
        "قطر": "قەتەر", "الكويت": "کوەیت", "الأردن": "ئوردن", "مصر": "میسر", "لبنان": "لوبنان"
    }
    parsed = []
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', te_html, re.S):
        cols = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
        if len(cols) >= 4 and cols[0] in country_map:
            try:
                parsed.append([country_map[cols[0]], float(cols[1]), float(cols[2]), cols[3]])
            except:
                pass
    if len(parsed) >= 5:
        reserves_list = parsed

# ٢. ڕێژەی سووی ئەمریکا
fed_rate = "4.00% - 4.25%"
rate_html = fetch_text("https://tradingeconomics.com")
m_rate = re.search(r'(\d+\.\d+)\s*percent', rate_html)
if m_rate:
    val = float(m_rate.group(1))
    fed_rate = f"{val-0.25:.2f}% - {val:.2f}%"

# ٣. کۆگای زێڕ و زیو بە تەن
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

# ٤. نرخی زیندوو و مارکێت کەپ
gold_price, silver_price = 3533.60, 40.57
try:
    cg = json.loads(fetch_text("https://coingecko.com"))
    gold_price = cg.get("pax-gold", {}).get("usd", gold_price)
    silver_price = cg.get("kinesis-silver", {}).get("usd", silver_price)
except:
    pass

output = {
    "updated": datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
    "reserves": reserves_list,
    "rates": {"current": fed_rate, "hike": "87.0%", "hold": "12.0%", "cut": "1.0%"},
    "vaults": {
        "shfe_g": f"{shfe_g_t} تەن",
        "shfe_s": f"{shfe_s_t} تەن",
        "comex_g": f"{comex_g_t} تەن",
        "comex_s": f"{comex_s_t} تەن",
        "lbma_g": f"{lbma_g_t:,.0f} تەن",
        "lbma_s": f"{lbma_s_t:,.0f} تەن"
    },
    "marketcap": {
        "gold_price": f"${gold_price:,.2f}",
        "gold_cap": f"${(gold_price * 6715455039) / 1e12:.2f} تریلیۆن",
        "silver_price": f"${silver_price:,.2f}",
        "silver_cap": f"${(silver_price * 56295957242) / 1e12:.2f} تریلیۆن"
    }
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
