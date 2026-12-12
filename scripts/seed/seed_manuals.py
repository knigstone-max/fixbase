"""Merge service-manual content into data/ (idempotent).
- adds manual-derived code records (marked "origin": "manual") to data/codes/<brand>.json
- enriches existing records (trigger / measure / manual_checks / test_modes / sources)
- writes data/testmodes.json
Run after seed_codes.py if base data is regenerated."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import manuals_samsung as MS
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def slug(s): return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")
P = os.path.join(ROOT, "data", "codes", "samsung.json")
codes = [c for c in json.load(open(P, encoding="utf-8")) if c.get("origin") != "manual"]
by = {(c["appliance"], c["code"]): c for c in codes}
tm_ids = {t["id"] for t in MS.TESTMODES}
added = enriched = 0
for app, lst in MS.NEW.items():
    for n in lst:
        s = slug(n["code"]) + ("-" + n["suffix"] if n["suffix"] else "")
        assert not any(c["appliance"] == app and c["slug"] == s for c in codes), (app, s)
        rec = {"brand": "samsung", "appliance": app, "code": n["code"], "slug": s, "variants": n["variants"], "meaning": n["meaning"],
               "fault_type": n["fault_type"], "causes": n["causes"], "checks": n["checks"], "parts": n["parts"], "safety": n["safety"],
               "models": n["models"], "range_note": n["range_note"], "notes": n["notes"], "sources": n["sources"], "confidence": "service-manual",
               "trigger": n["trigger"], "measure": n["measure"], "test_modes": n["test_modes"], "origin": "manual"}
        assert all(t in tm_ids for t in rec["test_modes"]), rec["test_modes"]
        codes.append(rec); added += 1
for (app, code), e in MS.ENRICH.items():
    c = by[(app, code)]
    for k in ("trigger", "measure", "manual_checks"):
        if k in e: c[k] = e[k]
    c["test_modes"] = e.get("test_modes", [])
    assert all(t in tm_ids for t in c["test_modes"])
    for s in e.get("sources", []):
        if s not in c["sources"]: c["sources"].append(s)
    c["confidence"] = "service-manual"; enriched += 1
for code, target in MS.DRYER_LINK.items():
    c = by[("dryer", code)]
    if MS.DRYER_HP_NOTE not in c["notes"]:
        c["notes"] = (c["notes"] + " " + MS.DRYER_HP_NOTE).strip()
    c["see_also"] = [f"samsung-dryer-{target}-dv90t"]
json.dump(codes, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from testmodes_web import TM_WEB
ALL_TM = MS.TESTMODES + TM_WEB
assert len({t["id"] for t in ALL_TM}) == len(ALL_TM), "duplicate test-mode id"
json.dump(ALL_TM, open(os.path.join(ROOT, "data", "testmodes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"samsung: +{added} manual codes, {enriched} enriched, {len(MS.DRYER_LINK)} dryer cross-notes; {len(ALL_TM)} test-mode procedures; total samsung {len(codes)}")
