import json, urllib.request, re, os
from datetime import datetime, timedelta
from playwright.sync_api import sync_playwright

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'}

def get(u):
    try:
        return urllib.request.urlopen(urllib.request.Request(u, headers=headers), timeout=15).read().decode('utf-8', 'ignore')
    except:
        return ""

old = {}
if os.path.exists("data.json"):
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            old = json.load(f)
    except:
        pass

now = datetime.utcnow() + timedelta(hours=3)
upd = now.strftime("%H:%M | %Y-%m-%d")

res = old.get("reserves", [
    ["ئەمریکا", 8133, 8133, "2026-09"], ["ئەڵمانیا", 3349, 3349, "2026-09"],
    ["ئیتاڵیا", 2452, 2452, "2026-06"], ["فەڕەنسا", 2437, 2437, "2026-06"],
    ["چین", 2410, 2346, "2026-09"], ["ڕووسیا", 2264, 2283, "2026-09"],
    ["سویسرا", 1040, 1040, "2026-06"], ["هیندستان", 881, 881, "2026-09"],
    ["ژاپۆن", 846, 846, "2026-09"], ["پۆڵەندا", 673, 632, "2026-09"],
    ["تورکیا", 532, 531, "2026-09"], ["سعودیە", 323, 323, "2026-06"],
    ["عێراق", 176, 176, "2026-06"], ["ئیمارات", 74.51, 73.52, "2026-06"]
])

rate = "4.00% - 4.25%"
u_rate = "https://tradingeconomics.com" + "/united-states/interest-rate"
mr = re.search(r'(\d+\.\d+)\s*percent', get(u_rate))
if mr:
    v = float(mr.group(1))
    rate = f"{v-0.25:.2f}% - {v:.2f}%"

def num(p, t, d):
    m = re.search(p, t)
    return float(m.group(1).replace(',', '')) if m else d

u_mc = "https://metalcharts.org"
v_old = old.get("vaults", {})

ss_raw = num(r'([\d,]+)\s*kg', get(u_mc + "/shfe/silver"), 0)
ss = round(ss_raw / 1000, 1) if ss_raw > 10000 else (v_old.get("shfe_s") or 1316.7)

sg_raw = num(r'([\d,]+)\s*kg', get(u_mc + "/shfe/gold"), 0)
sg = round(sg_raw / 1000, 2) if sg_raw > 1000 else (v_old.get("shfe_g") or 119.86)

cs_raw = num(r'hold\s*<strong>([\d.]+)\s*million', get(u_mc + "/comex/silver"), 0)
cs = round(cs_raw * 31.1035, 1) if cs_raw > 10 else (v_old.get("comex_s") or 8690.3)

cg_raw = num(r'hold\s*<strong>([\d.]+)\s*million', get(u_mc + "/comex/gold"), 0)
cg = round(cg_raw * 31.1035, 1) if cg_raw > 1 else (v_old.get("comex_g") or 674.9)

u_lb = "https://lbma.org.uk" + "/prices-and-data/london-vault-data"
lh = get(u_lb)
lg = num(r'gold held in London vaults was\s*([\d,]+)\s*tonnes', lh, v_old.get("lbma_g") or 9771.0)
ls = num(r'were also\s*([\d,]+)\s*tonnes of silver', lh, v_old.get("lbma_s") or 27992.0)
td = now.strftime("%m-%d")
hist = old.get("history", {
    "labels": ["10-01", "11-01", "12-01", "12-15", "12-31", td],
    "shfe_g": [115.2, 117.4, 118.9, 119.86, 119.86, sg],
    "shfe_s": [1410.5, 1385, 1360.2, 1342.5, 1316.7, ss],
    "comex_g": [720.4, 712, 705.3, 697.7, 674.9, cg],
    "comex_s": [8450, 8510.2, 8590.5, 8637.4, 8690.3, cs],
    "lbma_g": [9580, 9620, 9693, 9730, 9771, lg],
    "lbma_s": [29400, 29150, 28887, 28400, 27992, ls],
    "res_labels": ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"],
    "res_buy": [68.5, 82, 94.2, 75, 98.4, 106.99],
    "res_sell": [12, 24.5, 15, 31.2, 14, 19]
})
hist["shfe_g"][-1] = sg
hist["shfe_s"][-1] = ss
hist["comex_g"][-1] = cg
hist["comex_s"][-1] = cs
hist["lbma_g"][-1] = lg
hist["lbma_s"][-1] = ls

loc = {
    "erbil": "168,650", "baghdad": "169,800",
    "suli_sell": "168,650", "suli_buy": "168,600",
    "silver_sell": "1,397", "silver_buy": "1,395",
    "lira_sell": "773", "lira_buy": "771",
    "g22": "914,507", "g21": "872,939", "g18": "748,233", "g14": "581,959", "g9": "374,117",
    "ounce_gold": "3,576.32"
}
if "local" in old and isinstance(old["local"], dict):
    loc.update(old["local"])

u_tg = "https://t.me" + "/s/"
te = re.sub(r'<[^>]+>', ' ', get(u_tg + "Borsa_Erbil"))
me = re.findall(r'هەولێر\s*([\d,]{6,7})', te)
if me:
    loc["erbil"] = me[-1]
mb = re.findall(r'بغداد\s*([\d,]{6,7})', te)
if mb:
    loc["baghdad"] = mb[-1]

ts = re.sub(r'<[^>]+>', ' ', get(u_tg + "NrxiDraw24"))
ms = re.findall(r'([\d,]{6,7})\s*ع[ـ\s]*رض\s*([\d,]{6,7})\s*طل[ـ\s]*ب\s*پێنجی', ts)
if ms:
    loc["suli_sell"], loc["suli_buy"] = ms[-1][0], ms[-1][1]

m1 = re.findall(r'قاڵب زیو[^@]{1,120}?فرۆشتن\s*([\d,]{4,5})', ts)
if m1:
    loc["silver_sell"] = m1[-1]
m2 = re.findall(r'قاڵب زیو[^@]{1,120}?[كک]ڕین\s*([\d,]{4,5})', ts)
if m2:
    loc["silver_buy"] = m2[-1]
m3 = re.findall(r'لیرەی کەپسی دوبەی[^@]{1,120}?فرۆشتن\s*(\d{3})\b', ts)
if m3:
    loc["lira_sell"] = m3[-1]
m4 = re.findall(r'لیرەی کەپسی دوبەی[^@]{1,120}?[كک]ڕین\s*(\d{3})\b', ts)
if m4:
    loc["lira_buy"] = m4[-1]

# 1. هەوڵدان بۆ گرتنی داتای ڕاستەوخۆی تۆڕی بەیار گۆڵد
u_bg = "https://bayargolds.com" + "/market"
net_dumps = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=headers['User-Agent'])
        page = context.new_page()
        page.on("response", lambda r: net_dumps.append(r.text()) if ("bayar" in r.url or "firebase" in r.url or "api" in r.url or "market" in r.url) and r.status == 200 else None)
        page.goto(u_bg, wait_until="networkidle", timeout=35000)
        page.wait_for_timeout(5000)
        bg_text = page.inner_text("body") + "\n" + "\n".join(net_dumps)
        browser.close()

        trans = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
        bg_text = bg_text.translate(trans)

        for k, key in [("22", "g22"), ("21", "g21"), ("18", "g18"), ("14", "g14"), ("9", "g9")]:
            m = re.search(rf'(?:{k}K\s*GOLD|عەیار\s*{k}|"k{k}"|"{k}k")[^\d]{{0,40}}([3-9]\d{{2}}[,\.]?\d{{3}})', bg_text, re.S | re.I)
            if m:
                val = int(re.sub(r'[^\d]', '', m.group(1)))
                if 300000 <= val <= 1500000:
                    loc[key] = f"{val:,}"

        moz = re.search(r'(?:ئۆنسە|ounce)[^\d]{0,40}\$?([\d,]+\.\d{2})', bg_text, re.S | re.I)
        if moz:
            val = float(moz.group(1).replace(',', ''))
            if 2000 <= val <= 9000:
                loc["ounce_gold"] = f"{val:,.2f}"
except:
    pass

# 2. سەرچاوەی یەدەگی ناوخۆ لە کەناڵی تەلەگرامی NrxiDraw24 (ئەگەر پۆستی زێڕی هەبوو)
for k, key in [("22", "g22"), ("21", "g21"), ("18", "g18"), ("14", "g14"), ("9", "g9")]:
    mt = re.findall(rf'عەیار\s*{k}[^\d]{{1,20}}([3-9]\d{{2}},\d{{3}})', ts)
    if mt:
        loc[key] = mt[-1]

gp = float(loc.get("ounce_gold", "3,576.32").replace(',', ''))
sp = 42.27
u_cg = "https://coingecko.com" + "/api/v3/simple/price?ids=pax-gold,kinesis-silver&vs_currencies=usd"
try:
    j = json.loads(get(u_cg))
    sp = j.get("kinesis-silver", {}).get("usd", sp)
except:
    pass

out = {
    "updated": upd,
    "reserves": res,
    "rates": {"current": rate, "hike": "87.0%", "hold": "12.0%", "cut": "1.0%"},
    "vaults": {
        "shfe_g": sg, "shfe_g_prev": hist["shfe_g"][-2],
        "shfe_s": ss, "shfe_s_prev": hist["shfe_s"][-2],
        "comex_g": cg, "comex_g_prev": hist["comex_g"][-2],
        "comex_s": cs, "comex_s_prev": hist["comex_s"][-2],
        "lbma_g": lg, "lbma_g_prev": hist["lbma_g"][-2],
        "lbma_s": ls, "lbma_s_prev": hist["lbma_s"][-2]
    },
    "history": hist,
    "marketcap": {
        "gold_price": f"${gp:,.2f}",
        "gold_cap": f"${(gp * 6715455039) / 1e12:.2f} تریلیۆن",
        "silver_price": f"${sp:,.2f}",
        "silver_cap": f"${(sp * 56295957242) / 1e12:.2f} تریلیۆن"
    },
    "local": loc
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
