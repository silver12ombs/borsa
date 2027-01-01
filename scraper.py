import json, urllib.request, re
from datetime import datetime

headers = {'User-Agent': 'Mozilla/5.0'}

def fetch_text(url):
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read().decode('utf-8', errors='ignore')
    except:
        return ""

# ١. وەرگرتنی نرخی زێڕ و زیو و مارکێت کەپ بە شێوەی زیندوو
gold_price, silver_price = 3533.60, 40.57
try:
    cg = json.loads(fetch_text("https://coingecko.com"))
    gold_price = cg.get("pax-gold", {}).get("usd", gold_price)
    silver_price = cg.get("kinesis-silver", {}).get("usd", silver_price)
except:
    pass

# ٢. ڕاکێشانی داتای کۆگای شەنگەهای و کۆمێکس
shfe_html = fetch_text("https://metalcharts.org")
shfe_m = re.search(r'([\d,]+)\s*kg', shfe_html)
shfe_silver_tons = round(float(shfe_m.group(1).replace(',', '')) / 1000, 1) if shfe_m else 1316.7

comex_html = fetch_text("https://metalcharts.org")
comex_m = re.search(r'hold\s*<strong>([\d.]+)\s*million', comex_html)
comex_silver_tons = round(float(comex_m.group(1)) * 31.1035, 1) if comex_m else 8690.3

# ٣. کۆکردنەوەی هەموو داتاکان لە یەک فایلدا
output = {
    "updated": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    "marketcap": {
        "gold_price": gold_price,
        "gold_cap_t": round((gold_price * 6715455039) / 1e12, 2),
        "silver_price": silver_price,
        "silver_cap_t": round((silver_price * 56295957242) / 1e12, 2)
    },
    "vaults": {
        "shfe_gold": "119.86 تەن",
        "shfe_silver": f"{shfe_silver_tons} تەن",
        "comex_gold": "674.9 تەن",
        "comex_silver": f"{comex_silver_tons} تەن",
        "lbma_gold": "9,771 تەن",
        "lbma_silver": "27,992 تەن"
    }
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
