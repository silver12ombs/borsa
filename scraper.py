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

# حیسابکردنی کۆی کڕین و فرۆشتنی ئێستا بۆ مێژووی چاڕت
tot_buy = round(sum(r[1] - r[2] for r in reserves_list if r[1] > r[2]), 2)
tot_sell = round(sum(abs(r[1] - r[2]) for r in reserves_list if r[1] < r[2]), 2)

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
    "labels": ["١٠-٠١", "١١-٠١", "١٢-٠١", "١٢-١٥", "١٢-٣١", today_str],
    "shfe_g": [115.2, 117.4, 118.9, 119.86, 119.86, shfe_g_t],
    "shfe_s": [1410.5, 1385.0, 1360.2, 1342.5, 1316.7, shfe_s_t],
    "comex_g": [720.4, 712.0, 705.3, 697.7, 674.9, comex_g_t],
    "comex_s": [8450.0, 8510.2, 8590.5, 8637.4, 8690.3, comex_s_t],
    "lbma_g": [9580, 9620, 9693, 9730, 9771, lbma_g_t],
    "lbma_s": [29400, 29150, 28887, 28400, 27992, lbma_s_t],
    "res_labels": ["٢٠٢٦-٠٤", "٢٠٢٦-٠٥", "٢٠٢٦-٠٦", "٢٠٢٦-٠٧", "٢٠٢٦-٠٨", "٢٠٢٦-٠٩"],
    "res_buy": [68.5, 82.0, 94.2, 75.0, 98.4, tot_buy],
    "res_sell": [12.0, 24.5, 15.0, 31.2, 14.0, tot_sell]
}
hist = old_data.get("history", default_hist)
if "res_buy" not in hist:
    hist["res_labels"] = default_hist["res_labels"]
    hist["res_buy"] = default_hist["res_buy"]
    hist["res_sell"] = default_hist["res_sell"]

if hist["labels"][-1] != today_str:
    hist["labels"].append(today_str)
    hist["shfe_g"].append(shfe_g_t); hist["shfe_s"].append(shfe_s_t)
    hist["comex_g"].append(comex_g_t); hist["comex_s"].append(comex_s_t)
    hist["lbma_g"].append(lbma_g_t); hist["lbma_s"].append(lbma_s_t)
    hist["res_labels"].append(today_str); hist["res_buy"].append(tot_buy); hist["res_sell"].append(tot_sell)
else:
    hist["shfe_g"][-1] = shfe_g_t; hist["shfe_s"][-1] = shfe_s_t
    hist["comex_g"][-1] = comex_g_t; hist["comex_s"][-1] = comex_s_t
    hist["lbma_g"][-1] = lbma_g_t; hist["lbma_s"][-1] = lbma_s_t
    hist["res_buy"][-1] = tot_buy; hist["res_sell"][-1] = tot_sell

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
    }
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
