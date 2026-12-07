"""One-off: writes data/symptoms.json from symptoms_*.py + community harvest (scripts/seed/reddit_harvest.json)."""
import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from templates import SAFE
from symptoms_a import A
from symptoms_b import B
from symptoms_c import C_
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
H = os.path.join(os.path.dirname(__file__), "reddit_harvest.json")
APP_RE = {
    "washer": r"(?<!dish)wash(er|ing)|laundry|front.?load|top.?load",
    "dryer": r"dryer|drier",
    "dishwasher": r"dish ?washer",
    "fridge": r"fridge|refrigerator|freezer|ice ?maker",
    "ac": r"\bac\b|a/c|air ?con|mini.?split|heat ?pump|hvac",
    "oven": r"oven|range|stove|cooktop",
    "microwave": r"microwave",
}
def relevant(app, title):
    t = title.lower()
    if not re.search(APP_RE[app], t): return False
    if app == "washer" and re.search(r"dish ?washer", t) and not re.search(r"(?<!dish)washer|washing", t.replace("dishwasher", "")): return False
    return True
harvest = json.load(open(H)) if os.path.exists(H) else {}
KW = {"washer-not-draining":["לא מנקזת","לא מנקז","מים בתוף","נשארים מים","ניקוז"],"dishwasher-not-draining":["לא מנקז","מים עומדים","ניקוז"],
      "washer-not-spinning":["לא סוחט","כביסה רטובה"],"dryer-no-heat":["לא מחמם","אוויר קר"],"fridge-not-cooling-freezer-ok":["לא מקרר","חם במקרר"],
      "ac-not-cooling":["לא מקרר","חם"],"oven-not-heating":["לא מחמם","לא אופה"],"washer-not-heating":["לא מחממת","מים קרים"]}
out = []
for s in A + B + C_:
    s = dict(s)
    s["safety"] = [SAFE[k] for k in s["safety"]]
    s["codes"] = [list(k) for k in s["codes"]]
    s["keywords"] = KW.get(s["slug"], [])
    h = harvest.get(s["slug"])
    seen, th = set(), []
    for t in (h or {}).get("threads", []):
        if t["url"] in seen or not relevant(s["appliance"], t["title"]): continue
        seen.add(t["url"]); th.append(t)
    stems = [w[:5] for w in re.findall(r"[a-z]+", s["title"]["en"].lower()) if len(w) > 3 and w not in ("washer", "dryer", "dishwasher", "fridge", "won't", "doesn", "does", "with", "from", "after")]
    score = lambda t: sum(st in t["title"].lower() for st in stems)
    on_topic = [t for t in th if score(t) > 0]
    th = sorted(on_topic, key=score, reverse=True)
    if h and h.get("comments"):
        s["community"] = {"comments": h["comments"], "mentions": h["counts"], "threads": th[:5]}
    out.append(s)
json.dump(out, open(os.path.join(ROOT, "data", "symptoms.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "symptoms;", sum(1 for s in out if "community" in s), "with community sources")
