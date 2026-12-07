"""One-off authoring script: expands the brand tables + fault templates into data/codes/*.json.
After seeding, the JSON files in data/ are the source of truth; edit them directly."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from templates import T, SAFE
from codes_a import SAMSUNG, LG
from codes_b import BOSCH, SIEMENS, ELECTROLUX, INDESIT, WHIRLPOOL
from codes_c import HAIER, BEKO, MIELE, TADIRAN, ELECTRA
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BR = dict(samsung=SAMSUNG, lg=LG, bosch=BOSCH, siemens=SIEMENS, electrolux=ELECTROLUX, indesit=INDESIT,
          whirlpool=WHIRLPOOL, haier=HAIER, beko=BEKO, miele=MIELE, tadiran=TADIRAN, electra=ELECTRA)
def slug(s): return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")
total = 0
os.makedirs(os.path.join(ROOT, "data", "codes"), exist_ok=True)
for b, apps in BR.items():
    out = []
    seen = set()
    for app, blk in apps.items():
        for c in blk["codes"]:
            t = T[c["tpl"]]
            s = slug(c["code"])
            assert (app, s) not in seen, (b, app, s); seen.add((app, s))
            rec = {
              "brand": b, "appliance": app, "code": c["code"], "slug": s,
              "variants": c["variants"],
              "meaning": {"he": c["he"], "en": c["en"]},
              "fault_type": c["tpl"],
              "causes": c.get("causes", t["causes"]),
              "checks": c.get("checks", t["checks"]),
              "parts": c.get("parts", t["parts"]),
              "safety": [SAFE[k] for k in c.get("safety", t["safety"])],
              "models": c.get("models", blk["models"]),
              "range_note": c.get("range_note", ""),
              "notes": c.get("notes", ""),
              "sources": c.get("sources", blk["sources"]),
              "confidence": c.get("conf", blk["conf"]),
            }
            out.append(rec)
    json.dump(out, open(os.path.join(ROOT, "data", "codes", f"{b}.json"), "w"), ensure_ascii=False, indent=1)
    total += len(out)
    print(b, len(out), {a: len(v["codes"]) for a, v in apps.items()})
print("total", total)
