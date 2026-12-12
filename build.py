#!/usr/bin/env python3
"""FixBase static site generator. Python stdlib only.
Reads data/*.json and data/codes/*.json, writes dist/.
Env: BASE_PATH (e.g. /fixbase), SITE_URL (e.g. https://knigstone-max.github.io/fixbase)."""
import json, sys, os, re, shutil, html, glob, hashlib
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts"))
import panel_svg
BASE = os.environ.get("BASE_PATH", "/fixbase").rstrip("/")
SITE = os.environ.get("SITE_URL", "https://knigstone-max.github.io/fixbase").rstrip("/")
SITE_NAME = "FixBase"
TAGLINE = "קודי תקלה ותקלות נפוצות למכשירי חשמל ביתיים"

def load(p): return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
BRANDS = load("data/brands.json"); BR = {b["id"]: b for b in BRANDS}
APPS = load("data/appliances.json"); AP = {a["id"]: a for a in APPS}
CODES = []
for f in sorted(glob.glob(os.path.join(ROOT, "data/codes/*.json"))):
    CODES += json.load(open(f, encoding="utf-8"))
SYMS = load("data/symptoms.json")
TM_PATH = os.path.join(ROOT, "data/testmodes.json")
TMS = load("data/testmodes.json") if os.path.exists(TM_PATH) else []
TM = {t["id"]: t for t in TMS}
CB = {}
def tm_url(t): return url(f"test-mode/{t['id']}/")
def tms_for(brand=None, app=None):
    return [t for t in TMS if (brand is None or t["brand"] == brand or brand in t.get("also", [])) and (app is None or t["appliance"] == app)]
def tm_links(lst, title="מצב שירות / טסט"):
    if not lst: return ""
    return f'<section><h2 class="h2">{title}</h2><ul class="rel">' + "".join(f'<li><a href="{tm_url(t)}"><b dir="ltr">TEST</b> {E(BR[t["brand"]]["name"])} · {E(AP[t["appliance"]]["he"])} · <span dir="ltr">{E(t["platform"])}</span></a></li>' for t in lst) + '</ul></section>'
def comp_table(rows):
    if not rows: return ""
    h = '<div class="tbl-wrap"><table class="codes comp"><thead><tr><th>רכיב</th><th>ערך תקין</th><th>איפה / תנאי מדידה</th></tr></thead><tbody>'
    return h + "".join(f'<tr><td>{E(r["part"])}</td><td dir="ltr" class="val">{E(r["value"])}</td><td>{E(r.get("where",""))}</td></tr>' for r in rows) + '</tbody></table></div>'
SY = {s["slug"]: s for s in SYMS}
CONF = {"official": ("רשמי", "מקור יצרן", "ok"), "service-manual": ("מדריך שירות", "מתוך מדריך שירות של היצרן", "sm"),
        "community": ("קהילה / אתר תיקונים", "מקור משני: אתר תיקונים או דיווחי טכנאים", "cm")}
E = html.escape

def code_id(c): return f'{c["brand"]}-{c["appliance"]}-{c["slug"]}'
def url(p=""): return f"{BASE}/{p}".replace("//", "/") if p else f"{BASE}/"
def code_url(c): return url(f"code/{code_id(c)}/")
CODE_BY_KEY = {(c["brand"], c["appliance"], c["slug"]): c for c in CODES}

FT_KW = {"dry_tank":"מכל מים מלא ניקוז משאבה מצוף","dry_filter":"מסנן מוך לא מזוהה","dry_compressor":"מדחס משאבת חום","mw_sensor":"חיישן טמפרטורה מיקרוגל","mw_overheat":"התחממות מיקרוגל","drain":"לא מנקז ניקוז סתום משאבה","dw_drain":"לא מנקז ניקוז מים עומדים","inlet":"לא ממלא מים מילוי ברז","dw_inlet":"לא ממלא מים מילוי","door":"דלת לא ננעלת מנעול","door_stuck":"דלת לא נפתחת","unbalance":"רועדת לא סוחטת איזון","heater_wash":"לא מחמם חימום","dw_heater":"לא מחמם חימום","ntc":"חיישן טמפרטורה","motor":"מנוע תוף לא מסתובב","leak":"נזילה דולף מים בבסיס","dw_leak":"נזילה דולף מים בבסיס","suds":"קצף","voltage":"מתח חשמל","comm":"תקשורת כרטיס","board":"כרטיס","dry_temp":"לא מחמם חיישן","dry_overheat":"מתחמם לא מחמם","dry_vent":"פליטה סתומה לא מייבש","dry_motor":"תוף לא מסתובב רצועה","fr_evap_fan":"לא מקרר מאוורר קרח","fr_defrost":"הפשרה קרח לא מקרר","fr_compressor":"מדחס לא מקרר","fr_cond_fan":"מאוורר מעבה לא מקרר","dw_filter":"מסנן סתום לא מנקה","ac_freeze":"קרח לא מקרר","ac_lp":"חוסר גז לא מקרר","ac_comm":"תקשורת יחידה חיצונית","ac_hp":"לחץ גבוה לא מקרר"}

# reverse map: code -> symptoms that reference it
SYM_FOR_CODE = {}
for _c in CODES: CB[f'{_c["brand"]}-{_c["appliance"]}-{_c["slug"]}'] = _c
for s in SYMS:
    for k in s.get("codes", []):
        SYM_FOR_CODE.setdefault(tuple(k), []).append(s["slug"])

ICONS = {
 "washer": '<rect x="5" y="3" width="22" height="26" rx="3"/><circle cx="16" cy="18" r="7"/><circle cx="16" cy="18" r="3.5"/><path d="M9 7h4M21 7h1"/>',
 "dryer": '<rect x="5" y="3" width="22" height="26" rx="3"/><circle cx="16" cy="18" r="7"/><path d="M13 16c1.5-1.5 4.5 1.5 6 0M13 20c1.5-1.5 4.5 1.5 6 0M9 7h4"/>',
 "dishwasher": '<rect x="5" y="3" width="22" height="26" rx="3"/><path d="M5 9h22M9 6h3M10 15v8M14 14v9M18 15v8M22 14v9"/>',
 "fridge": '<rect x="8" y="2" width="16" height="28" rx="3"/><path d="M8 12h16M12 6v3M12 16v5"/>',
 "ac": '<rect x="3" y="7" width="26" height="11" rx="3"/><path d="M7 14h18M10 22c0 2-2 2-2 4M16 22v4M22 22c0 2 2 2 2 4"/>',
 "oven": '<rect x="4" y="3" width="24" height="26" rx="3"/><rect x="8" y="12" width="16" height="12" rx="2"/><circle cx="9" cy="7.5" r="1.3"/><circle cx="14" cy="7.5" r="1.3"/><circle cx="19" cy="7.5" r="1.3"/>',
 "microwave": '<rect x="2" y="7" width="28" height="18" rx="3"/><rect x="5" y="10" width="16" height="12" rx="2"/><path d="M25 11v2M25 16v2M25 21v0"/>',
}
def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS.get(name,"")}</svg>'

ASSET_V = ""
def page(title, body, desc="", path="", crumbs=None, wide=False):
    t = f"{title} | {SITE_NAME}" if title else f"{SITE_NAME} | {TAGLINE}"
    cr = ""
    if crumbs:
        parts = [f'<a href="{url()}">בית</a>'] + [f'<a href="{E(u)}">{E(n)}</a>' if u else f'<span aria-current="page">{E(n)}</span>' for n, u in crumbs]
        cr = '<nav class="crumbs" aria-label="מיקום">' + ' <span class="sep">›</span> '.join(parts) + '</nav>'
    canon = SITE + "/" + path if path else SITE + "/"
    return f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(t)}</title>
<meta name="description" content="{E(desc or TAGLINE)}">
<link rel="canonical" href="{E(canon)}">
<meta name="theme-color" content="#0f172a">
<link rel="manifest" href="{url("manifest.webmanifest")}">
<link rel="icon" href="{url("static/icon.svg")}" type="image/svg+xml">
<link rel="stylesheet" href="{url("static/style.css")}?v={ASSET_V}">
<script>try{{var t=localStorage.getItem("fb-theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(desc or TAGLINE)}"><meta property="og:type" content="website"><meta property="og:url" content="{E(canon)}">
</head>
<body>
<a class="skip" href="#main">דילוג לתוכן</a>
<header class="top">
 <div class="wrap top-in">
  <a class="logo" href="{url()}" aria-label="FixBase דף הבית"><span class="logo-mark">FB</span><span class="logo-txt">FixBase</span></a>
  <form class="top-search" action="{url("search/")}" role="search"><input name="q" type="search" placeholder="קוד, מותג או תקלה" aria-label="חיפוש" autocomplete="off" enterkeyhint="search"></form>
  <button class="theme-btn" type="button" aria-label="מצב כהה או בהיר" title="מצב כהה/בהיר"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path class="moon" d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
 </div>
</header>
<main id="main" class="wrap{" wide" if wide else ""}">
{cr}
{body}
</main>
<footer class="foot">
 <div class="wrap">
  <p class="disc"><strong>לטכנאים מוסמכים.</strong> המידע לעזר בלבד ולא מחליף את מדריך השירות של הדגם. לנתק חשמל לפני פתיחת מכסים. עבודה על גז, גז קירור, קבלים ומתח גבוה רק לבעלי הסמכה. <a href="{url("safety/")}">בטיחות ואחריות</a></p>
  <nav class="foot-nav"><a href="{url("symptom/")}">תקלות נפוצות</a><a href="{url("brand/")}">יצרנים</a><a href="{url("manuals/")}">מדריכי שירות</a>{f'<a href="{url("test-mode/")}">מצב שירות / טסט</a>' if TMS else ''}<a href="{url("sources/")}">מקורות</a><a href="{url("about/")}">אודות</a></nav>
  <p class="small">© {date.today().year} FixBase · קודים ושמות דגמים שייכים ליצרנים. האתר לא קשור לאף יצרן.</p>
 </div>
</footer>
<script src="{url("static/app.js")}?v={ASSET_V}" defer></script>
</body>
</html>'''

def write(rel, content):
    p = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)

def conf_badge(c):
    lab, title, cls = CONF[c]
    return f'<span class="badge conf-{cls}" title="{E(title)}">{E(lab)}</span>'

def ul(items, tag="ul", cls=""):
    if not items: return ""
    return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + "".join(f"<li>{E(i)}</li>" for i in items) + f"</{tag}>"

def src_li(u, full=False):
    if not u.startswith("http"):
        return f'<li><span class="manual-src">📘 {E(u)}</span> <span class="muted small">(מדריך שירות, לא מפורסם באתר)</span></li>'
    extra = f' <span class="muted small" dir="ltr">{E(u[:90])}</span>' if full == "short" else ""
    label = E(u) if full is True else E(host(u))
    return f'<li><a href="{E(u)}" rel="nofollow noopener" target="_blank"{" dir=ltr" if full is True else ""}>{label}</a>{extra}</li>'

def host(u):
    m = re.match(r"https?://([^/]+)", u); return m.group(1).replace("www.", "") if m else u

def code_table(rows, show_brand=False, show_app=False):
    h = '<div class="table-tools"><input class="tfilter" type="search" placeholder="סינון בטבלה (קוד או מילה)" aria-label="סינון"></div>'
    h += '<div class="tbl-wrap"><table class="codes"><thead><tr><th>קוד</th>'
    if show_brand: h += '<th>יצרן</th>'
    if show_app: h += '<th>מכשיר</th>'
    h += '<th>משמעות</th><th class="hide-sm">ודאות</th></tr></thead><tbody>'
    for c in rows:
        var = f'<span class="var">{E(" · ".join(c["variants"][:4]))}{"…" if len(c["variants"])>4 else ""}</span>' if c["variants"] else ""
        h += f'<tr data-k="{E((c["code"]+" "+" ".join(c["variants"])+" "+c["meaning"]["he"]+" "+c["meaning"]["en"]).lower())}"><td class="c"><a href="{code_url(c)}"><b dir="ltr">{E(c["code"])}</b></a>{var}</td>'
        if show_brand: h += f'<td>{E(BR[c["brand"]]["name"])}</td>'
        if show_app: h += f'<td>{E(AP[c["appliance"]]["he"])}</td>'
        h += f'<td><a href="{code_url(c)}">{E(c["meaning"]["he"])}</a><span class="en" dir="ltr">{E(c["meaning"]["en"])}</span></td><td class="hide-sm">{conf_badge(c["confidence"])}</td></tr>'
    h += '</tbody></table></div>'
    return h

def sym_card(s):
    return f'<a class="card sym" href="{url("symptom/"+s["slug"]+"/")}">{icon(AP[s["appliance"]]["icon"],"ico sm")}<span><b>{E(s["title"]["he"])}</b><small>{E(s["intro"][:80])}</small></span></a>'

def build():
    global ASSET_V
    if os.path.exists(DIST): shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT, "static"), os.path.join(DIST, "static"))
    hsh = hashlib.md5()
    for f in ("style.css", "app.js"): hsh.update(open(os.path.join(ROOT, "static", f), "rb").read())
    ASSET_V = hsh.hexdigest()[:8]
    pages = []
    by_ba = {}
    for c in CODES: by_ba.setdefault((c["brand"], c["appliance"]), []).append(c)
    brand_apps = {b["id"]: [a["id"] for a in APPS if (b["id"], a["id"]) in by_ba] for b in BRANDS}

    # ---------- home
    chips = "".join(f'<a class="chip" href="{url("brand/"+b["id"]+"/")}">{E(b["name"])}</a>' for b in BRANDS)
    tiles = ""
    for a in APPS:
        n = sum(1 for c in CODES if c["appliance"] == a["id"]); ns = sum(1 for s in SYMS if s["appliance"] == a["id"])
        meta = " · ".join(x for x in [f"{n} קודים" if n else "", f"{ns} תקלות" if ns else ""] if x)
        tiles += f'<a class="tile" href="{url(a["id"]+"/")}">{icon(a["icon"])}<b>{E(a["he"])}</b><small>{meta}</small></a>'
    popular = ["washer-not-draining","fridge-not-cooling-freezer-ok","dryer-no-heat","dishwasher-dishes-wet","washer-shakes-on-spin","ac-not-cooling","oven-not-heating","dishwasher-not-draining"]
    pop = "".join(sym_card(SY[s]) for s in popular if s in SY)
    tmhome = (f'<section><h2 class="h2">מצב שירות / טסט</h2><p class="muted small">כניסה למצב בדיקה, פעולה כפויה, קריאת תקלות ואיפוס, עם טבלאות ערכים.</p>' + tm_links(TMS, "").replace('<h2 class="h2"></h2>', '') + f'<p><a class="more" href="{url("test-mode/")}">כל הדפים ({len(TMS)})</a></p></section>') if TMS else ""
    body = f'''
<section class="hero">
 <h1>מה המכשיר מציג?</h1>
 <p class="lead">קוד תקלה, דגם או תיאור התקלה. {len(CODES)} קודים מ-{len(BRANDS)} יצרנים ו-{len(SYMS)} תקלות נפוצות.</p>
 <form class="big-search" action="{url("search/")}" role="search">
  <input id="q" name="q" type="search" placeholder="לדוגמה: E21, ‏4C, ‏לא מנקז" aria-label="חיפוש קוד תקלה, מותג או תקלה" autocomplete="off" enterkeyhint="search" autofocus>
  <button type="submit">חיפוש</button>
 </form>
 <div id="live" class="live" aria-live="polite"></div>
 <div class="chips" aria-label="יצרנים">{chips}</div>
</section>
<section><h2 class="h2">לפי סוג מכשיר</h2><div class="tiles">{tiles}</div></section>
{tmhome}
<section><h2 class="h2">תקלות נפוצות</h2><div class="cards">{pop}</div><p><a class="more" href="{url("symptom/")}">כל התקלות ({len(SYMS)})</a></p></section>
<section class="note-box"><b>בטיחות:</b> לנתק חשמל לפני כל פירוק. גז, גז קירור, קבלים ומיקרוגל: רק לבעלי הסמכה. <a href="{url("safety/")}">פירוט</a></section>
'''
    write("index.html", page("", body, path="")); pages.append("")

    # ---------- appliance pages
    for a in APPS:
        rows = [c for c in CODES if c["appliance"] == a["id"]]
        brands_here = [b for b in BRANDS if (b["id"], a["id"]) in by_ba]
        bl = "".join(f'<a class="card brandcard" href="{url("brand/"+b["id"]+"/"+a["id"]+"/")}"><b>{E(b["name"])}</b><small>{len(by_ba[(b["id"],a["id"])])} קודים</small></a>' for b in brands_here)
        syms = [s for s in SYMS if s["appliance"] == a["id"]]
        body = f'<h1 class="pt">{icon(a["icon"])} {E(a["he"])} <span class="en-h" dir="ltr">{E(a["en"])}</span></h1>'
        if syms: body += f'<section><h2 class="h2">תקלות נפוצות</h2><div class="cards">{"".join(sym_card(s) for s in syms)}</div></section>'
        if bl: body += f'<section><h2 class="h2">קודי תקלה לפי יצרן</h2><div class="cards brands">{bl}</div></section>'
        if rows: body += f'<section><h2 class="h2">כל הקודים ({len(rows)})</h2>{code_table(sorted(rows,key=lambda c:(c["brand"],c["code"])), show_brand=True)}</section>'
        if not rows: body += '<p class="muted">עדיין אין קודי תקלה למכשיר הזה במאגר. התקלות הנפוצות למעלה כבר זמינות.</p>'
        body += tm_links(tms_for(app=a["id"]), "מצבי שירות / טסט לפי יצרן")
        write(f'{a["id"]}/index.html', page(a["he"], body, desc=f'קודי תקלה ותקלות נפוצות ב{a["he"]}: ' + ", ".join(b["name"] for b in brands_here), path=a["id"]+"/", crumbs=[(a["he"], None)]))
        pages.append(a["id"]+"/")

    # ---------- brand index
    bl = "".join(f'<a class="card brandcard" href="{url("brand/"+b["id"]+"/")}"><b>{E(b["name"])}</b><small>{sum(len(by_ba[(b["id"],x)]) for x in brand_apps[b["id"]])} קודים · {" · ".join(AP[x]["he"] for x in brand_apps[b["id"]])}</small></a>' for b in BRANDS)
    write("brand/index.html", page("יצרנים", f'<h1 class="pt">יצרנים</h1><div class="cards brands">{bl}</div>', path="brand/", crumbs=[("יצרנים", None)])); pages.append("brand/")

    for b in BRANDS:
        apps = brand_apps[b["id"]]
        body = f'<h1 class="pt">{E(b["name"])} <span class="en-h">{E(b["he"])}</span></h1>'
        body += '<div class="cards">' + "".join(f'<a class="card brandcard" href="{url("brand/"+b["id"]+"/"+x+"/")}">{icon(AP[x]["icon"],"ico sm")}<span><b>{E(AP[x]["he"])}</b><small>{len(by_ba[(b["id"],x)])} קודים</small></span></a>' for x in apps) + '</div>'
        for x in apps:
            blk = by_ba[(b["id"], x)]
            body += f'<section><h2 class="h2">{E(AP[x]["he"])}</h2><p class="muted small">{E(blk[0]["models"])}</p>{code_table(blk)}</section>'
        body += tm_links(tms_for(b["id"]))
        write(f'brand/{b["id"]}/index.html', page(f'קודי תקלה {b["name"]}', body, desc=f'קודי תקלה {b["name"]}: ' + ", ".join(AP[x]["he"] for x in apps), path=f'brand/{b["id"]}/', crumbs=[("יצרנים", url("brand/")), (b["name"], None)]))
        pages.append(f'brand/{b["id"]}/')
        for x in apps:
            blk = by_ba[(b["id"], x)]
            srcs = sorted({s for c in blk for s in c["sources"]})
            body = f'<h1 class="pt">{icon(AP[x]["icon"])} {E(b["name"])} · {E(AP[x]["he"])}</h1><p class="muted">{E(blk[0]["models"])}</p>'
            body += f'<p class="small">{len(blk)} קודים. לחיצה על קוד פותחת גורמים, בדיקות וחלקים.</p>'
            body += code_table(blk)
            body += '<section class="srcs"><h2 class="h2">מקורות</h2><ul>' + "".join(src_li(s, "short") for s in srcs) + '</ul></section>'
            body = body.replace('<section class="srcs">', tm_links(tms_for(b["id"], x)) + '<section class="srcs">', 1)
            write(f'brand/{b["id"]}/{x}/index.html', page(f'קודי תקלה {b["name"]} {AP[x]["he"]}', body, desc=f'טבלת קודי תקלה ל{AP[x]["he"]} {b["name"]}: ' + ", ".join(c["code"] for c in blk[:20]), path=f'brand/{b["id"]}/{x}/', crumbs=[("יצרנים", url("brand/")), (b["name"], url("brand/"+b["id"]+"/")), (AP[x]["he"], None)]))
            pages.append(f'brand/{b["id"]}/{x}/')

    # ---------- code pages
    for c in CODES:
        b, a = BR[c["brand"]], AP[c["appliance"]]
        var = "".join(f'<span class="vchip" dir="ltr">{E(v)}</span>' for v in c["variants"])
        rel = [o for o in by_ba[(c["brand"], c["appliance"])] if o is not c and o["fault_type"] == c["fault_type"]][:6]
        other_brands = [o for o in CODES if o["appliance"] == c["appliance"] and o["brand"] != c["brand"] and o["fault_type"] == c["fault_type"]][:6]
        syms = [SY[s] for s in SYM_FOR_CODE.get((c["brand"], c["appliance"], c["slug"]), []) if s in SY]
        body = f'''<article class="code-page">
<header class="code-head">
 <div class="code-big" dir="ltr">{E(c["code"])}</div>
 <div class="code-meta"><div class="ba"><a href="{url("brand/"+b["id"]+"/")}">{E(b["name"])}</a> · <a href="{url("brand/"+b["id"]+"/"+a["id"]+"/")}">{E(a["he"])}</a></div>{conf_badge(c["confidence"])}</div>
</header>
<h1 class="meaning">{E(c["meaning"]["he"])}</h1>
<p class="en-line" dir="ltr">{E(b["name"])} {E(a["en"])} {E(c["code"])}: {E(c["meaning"]["en"])}</p>
{f'<div class="variants"><span class="lbl">מוצג גם כ:</span> {var}</div>' if var else ''}
{f'<div class="callout warn"><b>שימו לב:</b> {E(c["range_note"])}</div>' if c["range_note"] else ''}
<div class="actions"><button class="btn share" type="button">שיתוף</button><button class="btn copy" type="button" data-copy="{E(b["name"]+" "+a["he"]+" "+c["code"]+": "+c["meaning"]["he"])}">העתקה</button></div>
'''
        if c.get("trigger"): body += f'<section><h2 class="h2">מתי הקוד נרשם</h2><p>{E(c["trigger"])}</p></section>'
        if c["causes"]: body += f'<section><h2 class="h2">גורמים אפשריים <small>(מהנפוץ לנדיר)</small></h2>{ul(c["causes"],"ol","causes")}</section>'
        if c["checks"]: body += f'<section><h2 class="h2">בדיקות ושלבי עבודה</h2>{ul(c["checks"],"ol","steps")}</section>'
        if c.get("manual_checks"): body += f'<section><h2 class="h2">בדיקות לפי מדריך השירות</h2>{ul(c["manual_checks"],"ol","steps")}</section>'
        sa = [CB[i] for i in c.get("see_also", []) if i in CB]
        if sa: body += '<section class="callout"><h2 class="h2">פלטפורמה אחרת, אותו קוד</h2><ul class="rel">' + "".join(f'<li><a href="{code_url(o)}"><b dir="ltr">{E(o["code"])}</b> {E(o["meaning"]["he"])} <span class="muted small">({E(o["models"][:60])})</span></a></li>' for o in sa) + '</ul></section>'
        if c.get("measure"): body += f'<section><h2 class="h2">ערכי מדידה</h2>{comp_table(c["measure"])}<p class="small muted">ערכים מתוך מדריך השירות של הפלטפורמה. מדידת מתח נעשית כשהמכשיר מחובר; מדידת התנגדות רק כשהוא מנותק והמחבר מנותק מהכרטיס.</p></section>'
        if c["parts"]: body += '<section><h2 class="h2">חלקים נפוצים</h2><div class="parts">' + "".join(f'<span class="part">{E(p)}</span>' for p in c["parts"]) + '</div></section>'
        if c["safety"]: body += f'<section class="callout danger"><h2 class="h2">בטיחות</h2>{ul(c["safety"])}</section>'
        if c["notes"]: body += f'<section><h2 class="h2">הערות</h2><p>{E(c["notes"])}</p></section>'
        body += f'<section><h2 class="h2">דגמים</h2><p>{E(c["models"])}</p><p class="small muted">משמעות הקוד יכולה להשתנות בין סדרות. לאמת מול מדריך השירות של הדגם.</p></section>'
        body += tm_links([TM[i] for i in c.get("test_modes", []) if i in TM] or tms_for(c["brand"], c["appliance"]), "איך להיכנס למצב שירות")
        if syms: body += '<section><h2 class="h2">תקלות קשורות</h2><div class="cards">' + "".join(sym_card(s) for s in syms) + '</div></section>'
        if rel: body += '<section><h2 class="h2">קודים דומים ב-' + E(b["name"]) + '</h2><ul class="rel">' + "".join(f'<li><a href="{code_url(o)}"><b dir="ltr">{E(o["code"])}</b> {E(o["meaning"]["he"])}</a></li>' for o in rel) + '</ul></section>'
        if other_brands: body += '<section><h2 class="h2">אותה תקלה אצל יצרנים אחרים</h2><ul class="rel">' + "".join(f'<li><a href="{code_url(o)}"><b dir="ltr">{E(o["code"])}</b> {E(BR[o["brand"]]["name"])}: {E(o["meaning"]["he"])}</a></li>' for o in other_brands) + '</ul></section>'
        body += '<section class="srcs"><h2 class="h2">מקורות</h2><ul>' + "".join(src_li(s) for s in c["sources"]) + f'</ul><p class="small muted">רמת ודאות: {E(CONF[c["confidence"]][1])}. הניסוח שלנו, לא העתק של המקור.</p></section></article>'
        title = f'{b["name"]} {c["code"]} {a["he"]}: {c["meaning"]["he"]}'
        write(f'code/{code_id(c)}/index.html', page(title, body, desc=f'{b["name"]} {a["he"]} קוד {c["code"]}: {c["meaning"]["he"]}. גורמים, בדיקות וחלקים.', path=f'code/{code_id(c)}/', crumbs=[(b["name"], url("brand/"+b["id"]+"/")), (a["he"], url("brand/"+b["id"]+"/"+a["id"]+"/")), (c["code"], None)]))
        pages.append(f'code/{code_id(c)}/')

    # ---------- symptoms
    groups = ""
    for a in APPS:
        ss = [s for s in SYMS if s["appliance"] == a["id"]]
        if ss: groups += f'<section><h2 class="h2">{icon(a["icon"],"ico sm")} {E(a["he"])}</h2><div class="cards">{"".join(sym_card(s) for s in ss)}</div></section>'
    write("symptom/index.html", page("תקלות נפוצות", f'<h1 class="pt">תקלות נפוצות</h1><p class="muted">תיאור התקלה, גורמים לפי שכיחות, סדר בדיקה וחלקים.</p>{groups}', path="symptom/", crumbs=[("תקלות נפוצות", None)])); pages.append("symptom/")
    for s in SYMS:
        a = AP[s["appliance"]]
        causes = "".join(f'<li><b>{E(n)}</b>{(" <span class=" + chr(34) + "why" + chr(34) + ">" + E(w) + "</span>") if w else ""}</li>' for n, w in s["causes"])
        body = f'<article class="sym-page"><div class="sym-head">{icon(a["icon"])}<div><div class="ba"><a href="{url(a["id"]+"/")}">{E(a["he"])}</a></div><h1 class="meaning">{E(s["title"]["he"])}</h1><p class="en-line" dir="ltr">{E(s["title"]["en"])}</p></div></div><p class="lead">{E(s["intro"])}</p>'
        body += f'<section><h2 class="h2">גורמים לפי שכיחות</h2><ol class="causes rich">{causes}</ol></section>'
        body += f'<section><h2 class="h2">סדר אבחון</h2>{ul(s["flow"],"ol","steps flow")}</section>'
        if s["parts"]: body += '<section><h2 class="h2">חלקים נפוצים</h2><div class="parts">' + "".join(f'<span class="part">{E(p)}</span>' for p in s["parts"]) + '</div></section>'
        if s["tips"]: body += f'<section class="callout tip"><h2 class="h2">טיפים מהשטח</h2>{ul(s["tips"])}</section>'
        if s["safety"]: body += f'<section class="callout danger"><h2 class="h2">בטיחות</h2>{ul(s["safety"])}</section>'
        rc = [CODE_BY_KEY[tuple(k)] for k in s["codes"] if tuple(k) in CODE_BY_KEY]
        if rc: body += '<section><h2 class="h2">קודי תקלה קשורים</h2><ul class="rel">' + "".join(f'<li><a href="{code_url(o)}"><b dir="ltr">{E(o["code"])}</b> {E(BR[o["brand"]]["name"])}: {E(o["meaning"]["he"])}</a></li>' for o in rc) + '</ul></section>'
        if s.get("community"):
            cm = s["community"]
            body += f'<section class="srcs"><h2 class="h2">מקורות קהילה</h2><p class="small muted">הדירוג נבדק מול {cm["comments"]} תגובות בקהילות תיקון (Reddit). סיכום שלנו, בלי ציטוטים ובלי שמות משתמשים.</p><ul>' + "".join(f'<li><a href="{E(t["url"])}" rel="nofollow noopener" target="_blank">{E(t["title"])}</a> <span class="muted small">r/{E(t["sub"])}</span></li>' for t in cm["threads"]) + '</ul></section>'
            body = body.replace('<ul></ul></section>', '</section>')
        body += '</article>'
        write(f'symptom/{s["slug"]}/index.html', page(s["title"]["he"], body, desc=f'{s["title"]["he"]}: גורמים נפוצים, סדר אבחון וחלקים.', path=f'symptom/{s["slug"]}/', crumbs=[("תקלות נפוצות", url("symptom/")), (s["title"]["he"], None)]))
        pages.append(f'symptom/{s["slug"]}/')

    # ---------- test / service mode pages
    if TMS:
        cnt = {k: sum(1 for t in TMS if t.get("confidence", "service-manual") == k) for k in CONF}
        idx = '<h1 class="pt">מצב שירות / טסט</h1><p class="muted">איך נכנסים למצב בדיקה, מה כל שלב בודק, קריאת תקלות שמורות, מחיקה ויציאה. לפי יצרן, מוצר ופלטפורמה, עם תרשים לחצנים לכל הליך.</p>'
        idx += f'<p class="small">{len(TMS)} הליכים · ' + " · ".join(f'{CONF[k][0]}: {v}' for k, v in cnt.items() if v) + '</p>'
        idx += '<input class="tm-filter" id="tmf" type="search" placeholder="סינון: מותג, מוצר, דגם (למשל LG, מדיח, WM)" aria-label="סינון הליכים">'
        for b in BRANDS:
            bl = tms_for(b["id"])
            if not bl: continue
            idx += f'<section class="tm-group" data-g><h2 class="h2">{E(b["name"])} <span class="en-h">{E(b["he"])}</span></h2>'
            for a in APPS:
                lst = tms_for(b["id"], a["id"])
                if not lst: continue
                idx += f'<h3 class="small muted">{icon(a["icon"],"ico sm")} {E(a["he"])}</h3><ul class="rel">' + "".join(
                    f'<li data-t="{E((b["name"]+" "+b["he"]+" "+a["he"]+" "+a["en"]+" "+t["platform"]+" "+t.get("models","")).lower())}"><a href="{tm_url(t)}"><b dir="ltr">TEST</b> <span dir="auto">{E(t["platform"])}</span> {conf_badge(t.get("confidence","service-manual"))}</a></li>' for t in lst) + '</ul>'
            idx += '</section>'
        idx += """<script>(function(){var f=document.getElementById('tmf');if(!f)return;f.addEventListener('input',function(){var q=f.value.trim().toLowerCase();document.querySelectorAll('.tm-group').forEach(function(g){var any=0;g.querySelectorAll('li[data-t]').forEach(function(li){var ok=!q||li.dataset.t.indexOf(q)>-1;li.style.display=ok?'':'none';if(ok)any=1});g.style.display=any?'':'none'})})})();</script>"""
        write("test-mode/index.html", page("מצב שירות / טסט", idx, path="test-mode/", crumbs=[("מצב שירות", None)])); pages.append("test-mode/")
    for t in TMS:
        b, a = BR[t["brand"]], AP[t["appliance"]]
        body = f'<article class="tm-page"><h1 class="pt">{E(t.get("label", "מצב שירות"))}: {E(b["name"])} · {E(a["he"])} <span class="en-h" dir="auto">{E(t["platform"])}</span></h1>'
        if t.get("models"): body += f'<p class="muted">דגמים / סדרות: {E(t["models"])}</p>'
        body += f'<div class="tm-conf">{conf_badge(t.get("confidence","service-manual"))}</div>'
        body += '<section class="callout danger"><h2 class="h2">בטיחות</h2>' + ul(t.get("safety") or ["בבדיקות במצב שירות הרכיבים מקבלים מתח. לא לגעת בחיבורים פתוחים, ולנתק חשמל לפני פירוק או מדידת התנגדות."]) + '</section>'
        for k, pnl in enumerate(t.get("panels", [])):
            body += f'<section class="tm-proc"><h2 class="h2">{E(pnl.get("title", "תרשים לחצנים"))}</h2>'
            if pnl.get("applies"): body += f'<p class="small muted">{E(pnl["applies"])}</p>'
            body += f'<figure class="panel-fig">{panel_svg.render(pnl, f"p{k}")}{panel_svg.legend(pnl)}<figcaption class="pnl-note">התרשים סכמטי. סידור הלחצנים בלוח שלכם יכול להיות שונה. הקובע הוא שם הלחצן כפי שמודפס עליו.</figcaption></figure>'
            for key2, ttl2 in (("after", "מה קורה אחר כך"),):
                if pnl.get(key2): body += f'{ul(pnl[key2], "ol", "steps")}'
            body += '</section>'
        for key, ttl in (("enter", "כניסה"), ("history", "קריאת היסטוריית תקלות"), ("clear", "מחיקת תקלות"), ("exit", "יציאה")):
            if t.get(key): body += f'<section><h2 class="h2">{ttl}</h2>{ul(t[key], "ol", "steps")}</section>'
            if key == "enter" and t.get("steps"):
                body += '<section><h2 class="h2">שלבי הבדיקה</h2><div class="tbl-wrap"><table class="codes"><thead><tr><th>שלב / תצוגה</th><th>מה נבדק</th></tr></thead><tbody>' + "".join(f'<tr><td dir="auto" class="k">{E(x["key"])}</td><td>{E(x["action"])}</td></tr>' for x in t["steps"]) + '</tbody></table></div></section>'
        if t.get("errors"): body += '<section><h2 class="h2">תקלות ובדיקות</h2><div class="tbl-wrap"><table class="codes comp"><thead><tr><th>תצוגה / פריט</th><th>משמעות</th><th>בדיקה</th></tr></thead><tbody>' + "".join(f'<tr><td class="k">{E(x["key"])}</td><td>{E(x.get("meaning",""))}</td><td>{E(x.get("check",""))}</td></tr>' for x in t["errors"]) + '</tbody></table></div></section>'
        if t.get("components"): body += f'<section><h2 class="h2">טבלת בדיקת רכיבים</h2>{comp_table(t["components"])}</section>'
        if t.get("notes"): body += f'<section><h2 class="h2">הערות</h2>{ul(t["notes"])}</section>'
        rc = [o for o in CODES if t["id"] in o.get("test_modes", [])] or [o for o in CODES if o["brand"] == t["brand"] and o["appliance"] == t["appliance"]][:0]
        if rc: body += '<section><h2 class="h2">קודי תקלה בפלטפורמה</h2><ul class="rel">' + "".join(f'<li><a href="{code_url(o)}"><b dir="ltr">{E(o["code"])}</b> {E(o["meaning"]["he"])}</a></li>' for o in rc) + '</ul></section>'
        body += '<section class="srcs"><h2 class="h2">מקור</h2><ul>' + "".join(src_li(x) for x in t["sources"]) + '</ul><p class="small muted">הניסוח שלנו. מדריך השירות עצמו לא מפורסם באתר.</p></section></article>'
        write(f'test-mode/{t["id"]}/index.html', page(f'מצב שירות {b["name"]} {a["he"]} {t["platform"]}', body, desc=f'איך להיכנס למצב טסט/שירות ב{a["he"]} {b["name"]} ({t["platform"]}), שלבי בדיקה, היסטוריית תקלות ואיפוס.', path=f'test-mode/{t["id"]}/', crumbs=[("מצב שירות", url("test-mode/")), (f'{b["name"]} · {a["he"]}', None)]))
        pages.append(f'test-mode/{t["id"]}/')

    # ---------- static-ish pages
    write("search/index.html", page("חיפוש", f'<h1 class="pt">חיפוש</h1><form class="big-search" action="{url("search/")}" role="search"><input id="q" name="q" type="search" placeholder="קוד, מותג, דגם או תקלה" aria-label="חיפוש" autocomplete="off" enterkeyhint="search"><button type="submit">חיפוש</button></form><div id="filters" class="chips small-chips"></div><div id="live" class="live results" aria-live="polite"></div><noscript><p>החיפוש דורש JavaScript. אפשר לעבור על <a href="{url("brand/")}">טבלאות הקודים</a>.</p></noscript>', path="search/", crumbs=[("חיפוש", None)])); pages.append("search/")
    manuals = f'''<h1 class="pt">מדריכי שירות וסיכומים</h1>
<div class="callout tip"><b>בבנייה (שלב 2).</b> האזור הזה עדיין לא פעיל.</div>
<p>מה יהיה כאן:</p>
<ol class="steps">
<li>התחברות עם אימייל וסיסמה.</li>
<li>העלאת מדריך שירות כ-PDF או כתמונות (צילום של דפים מהשטח), עם יצרן, דגם וסוג מכשיר.</li>
<li>סיכום טכני לכל מדריך: סקירה, שלבי תיקון, חלקים ומק"טים, אזהרות בטיחות, טבלת קודים וקישור לדפי הקודים באתר.</li>
<li>חיפוש בתוך המדריכים לפי דגם וקוד.</li>
</ol>
<p class="muted small">מדריכים יעלו רק למשתמשים מחוברים. מדריכי שירות מוגנים בזכויות יוצרים של היצרנים, ולכן הקבצים עצמם יישמרו פרטיים והסיכומים יהיו בניסוח שלנו.</p>'''
    write("manuals/index.html", page("מדריכי שירות", manuals, path="manuals/", crumbs=[("מדריכי שירות", None)])); pages.append("manuals/")
    safety = '''<h1 class="pt">בטיחות ואחריות</h1>
<div class="callout danger"><ul>
<li>לנתק מהחשמל לפני פתיחת מכסה או פאנל. מפסק ייעודי עדיף על שליפת תקע כשלא רואים אותו.</li>
<li>קבלים בכרטיסי אינוורטר ובמזגנים נשארים טעונים אחרי ניתוק. למדוד מתח DC לפני מגע.</li>
<li>מיקרוגל: מתח גבוה מאוד וקבל טעון. עבודה לטכנאי מוסמך בלבד.</li>
<li>גז בישול ומייבשי גז: לסגור ברז גז. ריח גז = לצאת ולאוורר, לא להפעיל חשמל, להזמין טכנאי גז מוסמך.</li>
<li>גז קירור (מקררים ומזגנים): עבודה על המערכת רק לטכנאי קירור מוסמך. אסור לשחרר גז לאוויר.</li>
<li>מים חמים בתוף ובמדיח. לחכות לפני ניקוז.</li>
<li>מכשירים כבדים: להזיז בשניים.</li>
</ul></div>
<p>FixBase הוא כלי עזר לטכנאים מוסמכים. המידע נאסף ממקורות יצרן, ממדריכי שירות ומאתרי תיקון, ונכתב מחדש בניסוח שלנו. משמעות קודים משתנה בין דגמים וסדרות, ולכן תמיד לאמת מול מדריך השירות של הדגם. השימוש במידע באחריות המשתמש.</p>
<p>לכל קוד מצוינת רמת ודאות: <b>רשמי</b> (עמוד תמיכה של היצרן), <b>מדריך שירות</b> (מסמך טכני של היצרן) או <b>קהילה / אתר תיקונים</b> (מקור משני).</p>'''
    write("safety/index.html", page("בטיחות ואחריות", safety, path="safety/", crumbs=[("בטיחות", None)])); pages.append("safety/")
    # sources page
    sb = '<h1 class="pt">מקורות</h1><p class="muted">מקורות לכל יצרן וסוג מכשיר. הקודים הם עובדות טכניות; ההסברים בניסוח שלנו.</p>'
    for b in BRANDS:
        for x in brand_apps[b["id"]]:
            blk = by_ba[(b["id"], x)]
            srcs = sorted({s for c in blk for s in c["sources"]})
            sb += f'<section class="srcs"><h2 class="h2">{E(b["name"])} · {E(AP[x]["he"])} {conf_badge(blk[0]["confidence"])}</h2><ul>' + "".join(src_li(s, True) for s in srcs) + '</ul></section>'
    msrc = sorted({x for t in TMS for x in t["sources"]} | {x for c in CODES for x in c["sources"] if not x.startswith("http")})
    if msrc: sb += '<section class="srcs"><h2 class="h2">מדריכי שירות והערות טכניות</h2><p class="small muted">המידע נכתב מחדש במילים שלנו. הקבצים עצמם לא מפורסמים באתר.</p><ul>' + "".join(src_li(x) for x in msrc) + '</ul></section>'
    sb += '<section class="srcs"><h2 class="h2">קהילה</h2><p>דפי התקלות הנפוצות מדורגים לפי תגובות ב-r/appliancerepair, ‏r/fixit ו-r/HomeImprovement (דרך ארכיון PullPush הציבורי). הקישורים לשרשורים מופיעים בכל דף תקלה.</p></section>'
    write("sources/index.html", page("מקורות", sb, path="sources/", crumbs=[("מקורות", None)])); pages.append("sources/")
    about = f'<h1 class="pt">אודות FixBase</h1><p>מאגר קודי תקלה ותקלות נפוצות למכשירי חשמל ביתיים, לטכנאים בשטח. מהיר, עובד בנייד וגם בלי קליטה בדפים שכבר נפתחו.</p><ul><li>{len(CODES)} קודי תקלה</li><li>{len(BRANDS)} יצרנים</li><li>{len(SYMS)} תקלות נפוצות</li></ul><p>בהמשך: העלאת מדריכי שירות עם סיכום טכני, וגרסה באנגלית.</p><p class="small muted">עודכן: {date.today().isoformat()}</p>'
    write("about/index.html", page("אודות", about, path="about/", crumbs=[("אודות", None)])); pages.append("about/")
    write("404.html", page("לא נמצא", f'<h1 class="pt">הדף לא נמצא</h1><p>אפשר לחפש קוד או תקלה:</p><form class="big-search" action="{url("search/")}"><input name="q" type="search" placeholder="קוד או תקלה"><button>חיפוש</button></form>'))

    # ---------- search index
    docs = []
    for c in CODES:
        b, a = BR[c["brand"]], AP[c["appliance"]]
        docs.append({"id": "c:" + code_id(c), "t": "c", "code": c["code"], "var": "|".join(c["variants"]), "title": c["meaning"]["he"], "en": c["meaning"]["en"],
                     "brand": b["name"] + " " + b["he"], "app": a["he"] + " " + a["en"], "kw": c["models"] + " " + " ".join(c["parts"]) + " " + FT_KW.get(c["fault_type"], ""),
                     "u": code_url(c), "b": b["id"], "a": a["id"], "bn": b["name"], "an": a["he"], "cf": c["confidence"]})
    for s in SYMS:
        a = AP[s["appliance"]]
        docs.append({"id": "s:" + s["slug"], "t": "s", "code": "", "var": "", "title": s["title"]["he"], "en": s["title"]["en"], "brand": "", "app": a["he"] + " " + a["en"],
                     "kw": s["intro"] + " " + " ".join(n for n, _ in s["causes"]) + " " + " ".join(s.get("keywords", [])), "u": url("symptom/" + s["slug"] + "/"), "b": "", "a": a["id"], "bn": "", "an": a["he"], "cf": ""})
    for b in BRANDS:
        docs.append({"id": "b:" + b["id"], "t": "b", "code": "", "var": "", "title": b["name"], "en": b["name"], "brand": b["name"] + " " + b["he"], "app": "", "kw": "", "u": url("brand/" + b["id"] + "/"), "b": b["id"], "a": "", "bn": b["name"], "an": "", "cf": ""})
    for t in TMS:
        b, a = BR[t["brand"]], AP[t["appliance"]]
        docs.append({"id": "t:" + t["id"], "t": "t", "code": "", "var": "", "title": f'{t.get("label", "מצב שירות / טסט")} {b["name"]} {a["he"]}', "en": f'{b["name"]} {a["en"]} test mode service mode diagnostic {t["platform"]}',
                     "brand": b["name"] + " " + b["he"], "app": a["he"] + " " + a["en"], "kw": ("בדיקות שירות בדיקת רכיבים מתח גבוה " if t.get("label") else "טסט מצב טסט ") + "מצב שירות מצב בדיקה פעולה כפויה הפשרה כפויה אבחון עצמי דיאגנוסטיקה היסטוריית תקלות איפוס ביטול תקלה forced defrost self diagnosis " + t["platform"] + " " + t.get("models", "") + " " + " ".join(x["key"] for x in t.get("errors", [])),
                     "u": tm_url(t), "b": b["id"], "a": a["id"], "bn": b["name"], "an": a["he"], "cf": "service-manual", "pf": t["platform"]})
    write("search-index.json", json.dumps({"v": ASSET_V, "docs": docs}, ensure_ascii=False, separators=(",", ":")))
    # ---------- sitemap, robots, manifest, sw
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}/{p}</loc></url>" for p in pages) + "</urlset>"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    write("manifest.webmanifest", json.dumps({"name": "FixBase", "short_name": "FixBase", "lang": "he", "dir": "rtl", "start_url": url(), "scope": url(), "display": "standalone", "background_color": "#0f172a", "theme_color": "#0f172a", "icons": [{"src": url("static/icon.svg"), "sizes": "any", "type": "image/svg+xml"}]}, ensure_ascii=False))
    sw = open(os.path.join(ROOT, "static", "sw.template.js"), encoding="utf-8").read().replace("__V__", ASSET_V).replace("__BASE__", BASE)
    write("sw.js", sw)
    open(os.path.join(DIST, ".nojekyll"), "w").close()
    print(f"built {len(pages)} pages, {len(CODES)} codes, {len(SYMS)} symptoms -> dist/ (base {BASE or '/'})")

if __name__ == "__main__":
    build()
