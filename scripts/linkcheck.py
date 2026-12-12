"""Check internal links in dist/ (BASE_PATH=/fixbase). Usage: python3 scripts/linkcheck.py"""
import os, re, sys, urllib.parse
D = os.path.join(os.path.dirname(__file__), "..", "dist"); BASE = "/fixbase"
bad = 0; n = 0
for root, _, fs in os.walk(D):
    for f in fs:
        if not f.endswith(".html"): continue
        p = os.path.join(root, f); h = open(p, encoding="utf-8").read()
        for u in re.findall(r'(?:href|src)="([^"#?]+)', h):
            if u.startswith(("http", "mailto:", "tel:", "data:", "javascript:")): continue
            n += 1
            if u.startswith(BASE): t = os.path.join(D, urllib.parse.unquote(u[len(BASE):]).lstrip("/"))
            elif u.startswith("/"): print("ABS-NOBASE", p, u); bad += 1; continue
            else: t = os.path.normpath(os.path.join(root, urllib.parse.unquote(u)))
            if os.path.isdir(t): t = os.path.join(t, "index.html")
            if not os.path.exists(t): print("BROKEN", os.path.relpath(p, D), u); bad += 1
print(f"{n} links, {bad} errors"); sys.exit(1 if bad else 0)
