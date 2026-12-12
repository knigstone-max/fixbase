# FixBase – Architecture

Static, Hebrew-first (RTL) reference for appliance technicians. Codes and model names stay in English.
Zero running cost: GitHub Pages + Python stdlib build + client-side search. No server, no paid API.

## 1. How it works

```
data/*.json  ──►  build.py (stdlib)  ──►  dist/  ──►  GitHub Actions  ──►  GitHub Pages
   ▲                                       │
scripts/seed/*.py                          ├─ HTML pages (one per code / symptom / brand / appliance)
(write data/ from curated tables)          ├─ search-index.json  (prebuilt, ~compact docs)
                                           ├─ sw.js (offline cache)  manifest.webmanifest
                                           └─ sitemap.xml robots.txt 404.html .nojekyll
```

- **Source of truth is `data/`.** Pages are never edited by hand. Seed scripts are just a convenient way to author the JSON; later the CMS (phase 2) can write the same files.
- **Search:** MiniSearch 7.2 (MIT, vendored in `static/minisearch.js`). Order of matching:
  1. exact match on normalized code or any variant (`E21`, `e-21`, `4c`, `1 4C` → same key),
  2. MiniSearch, prefix + fuzzy (0.2, only for terms > 4 chars), AND first,
  3. if < 5 hits: OR search with Hebrew/English stop-words removed (`לא`, `של`, `not`…).
  Fields boosted: code > variants > title > brand > appliance > English meaning > keywords (models, parts, fault-type words in Hebrew such as "לא מנקז").
- **Offline:** service worker caches the shell, CSS/JS, the search index and every page visited. Brand/appliance code tables work offline once opened.
- **Theme:** `prefers-color-scheme` by default, toggle stores choice in `localStorage`.
- **Performance:** no framework, one CSS (~10KB), one app JS, MiniSearch + index loaded lazily on first focus of the search box. Assets cache-busted with `?v=<md5>`.

## 2. URL structure

| URL | Content |
|---|---|
| `/` | Big search box, brand chips, appliance tiles, top symptoms |
| `/<appliance>/` | `washer`, `dryer`, `dishwasher`, `fridge`, `ac`, `oven`, `microwave`: brands with codes + symptoms |
| `/brand/` | All brands |
| `/brand/<brand>/` | Appliances covered for the brand, sources |
| `/brand/<brand>/<appliance>/` | Full code table with an instant filter (offline-friendly) |
| `/code/<brand>-<appliance>-<code>/` | One code: meaning, variants, causes (most likely first), checks, parts, safety, models, related symptoms, same fault at other brands, sources |
| `/symptom/` and `/symptom/<slug>/` | Symptom index and pages: causes ranked, diagnostic flow, parts, safety, related codes, community sources |
| `/test-mode/` and `/test-mode/<brand>-<appliance>-<platform>/` | Service / test mode: entry, test steps, fault history, clearing, exit, component values |
| `/search/?q=` | Full results page (shareable) |
| `/manuals/` | Placeholder for phase 2 |
| `/safety/` `/sources/` `/about/` | Disclaimer, all sources, about |

## 3. Data schema

`data/brands.json` – `[{id, name, he}]`
`data/appliances.json` – `[{id, he, en, icon}]`

`data/codes/<brand>.json` – array of:

```jsonc
{
  "brand": "samsung", "appliance": "washer",
  "code": "4C", "slug": "4c",
  "variants": ["4E", "nF", "1 4C", "E1"],      // other displays of the same fault
  "meaning": {"he": "...", "en": "Water not filling"},
  "fault_type": "inlet",                      // template key, groups "same fault at other brands"
  "causes": ["..."],                          // ordered, most likely first
  "checks": ["..."],                          // field steps, in order
  "parts":  ["..."],
  "safety": ["..."],                          // expanded from keys: elec, water, hot, glass, gas, refrig, cap, hv, heavy, heat, lint
  "models": "series / years text",
  "range_note": "...", "notes": "...",
  "sources": ["https://..."],
  "confidence": "official | service-manual | community"
}
```

`data/symptoms.json` – array of:

```jsonc
{
  "slug": "washer-not-draining", "appliance": "washer",
  "title": {"he": "...", "en": "..."},
  "intro": "...",
  "causes": [{"name": "...", "why": "..."}],  // ranked by field experience + community mention counts
  "flow": ["..."], "parts": ["..."], "safety": ["..."], "tips": ["..."],
  "codes": [["samsung","washer","5c"]],
  "keywords": ["..."],
  "community": {"comments": 300, "mentions": {"pump": 108}, "threads": ["https://reddit.com/..."]}
}
```

`data/testmodes.json` (optional; pages appear only when it has entries) – array of:

```jsonc
{
  "id": "<brand>-<appliance>-<platform>",     // URL: /test-mode/<id>/
  "brand": "samsung", "appliance": "washer", "platform": "...", "models": "...",
  "enter":   ["numbered steps, key combos and timing, labels exactly as on the panel"],
  "steps":   [{"key": "display / step", "action": "what it tests"}],
  "history": ["how to read stored faults"], "clear": ["..."], "exit": ["..."],
  "errors": [{"key": "display / LED / blink count", "meaning": "...", "check": "..."}],
  "components": [{"part": "...", "value": "e.g. 20–40 Ω", "where": "connector / condition"}],
  "confidence": "service-manual | community", "label": "optional page title instead of 'מצב שירות'",
  "safety": ["..."], "notes": ["..."],
  "sources": ["<manual name / model>"]          // a label, not a URL; manuals are never republished
}
```

Manual content lives in `scripts/seed/manuals_<brand>.py`; `scripts/seed/seed_manuals.py` merges it idempotently into `data/codes/` (records marked `"origin": "manual"`) and writes `data/testmodes.json`. When a code means different things on different platforms, the manual record gets its own slug (e.g. `tc-dv90t`) and the generic record links to it via `see_also`.

Code records may also carry `manual_checks`, `see_also`, `trigger` (when the fault is logged), `measure` (same shape as `components`), and `test_modes` (ids). A `sources` item that is not a URL is rendered as a service-manual label. Test-mode pages are linked from brand, brand/appliance, appliance and code pages, and indexed for search ("טסט", "מצב שירות", "test mode", brand, platform).

Rules for content: never invent a code; each code must have a source; text is written in our own words; Reddit/forum content is summarized, never quoted, never attributed to a user name; thread links appear as "community sources".

## 4. Repo tree

```
fixbase/
├─ build.py                    # site generator (stdlib only)
├─ data/
│  ├─ brands.json  appliances.json  symptoms.json
│  └─ codes/<brand>.json       # 12 files
├─ scripts/
│  ├─ seed/                    # templates.py, codes_[abc].py, symptoms_[abc].py, seed_*.py, reddit_harvest.json
│  └─ test_site.py             # Playwright smoke test (search E21 / 4C / לא מנקז, 390px, dark)
├─ static/                     # style.css app.js sw.template.js minisearch.js icon.svg
├─ docs/ARCHITECTURE.md
└─ .github/workflows/pages.yml # configure-pages → build → upload-pages-artifact → deploy-pages
```

## 5. Phase 2 – manuals upload + summaries (free tier)

**Recommendation: a new free Supabase project `fixbase-cms`**, not the techsite-cms project.
Reasons: separate auth users, separate RLS, no risk to techsite data, independent pausing. Caveat: the free plan allows **2 active projects per org**. If that slot is needed elsewhere, fall back to techsite-cms with a separate private bucket `fixbase-manuals` and tables prefixed `fb_`.

Free-tier limits to design around: 1 GB file storage, 50 MB max per upload, 500 MB database, 50k monthly auth users, 5 GB egress, project pauses after 7 days without activity (a weekly ping routine or the build itself keeps it awake).

Design:
- Storage: private bucket `manuals`, path `<brand>/<appliance>/<model>/<file>.pdf`. Reject > 50 MB in the client; recommend compressing scans.
- Tables (RLS on):
  - `manuals(id, brand, appliance, models text[], title, lang, kind[service|user|wiring|parts], storage_path, pages, uploaded_by, status[pending|summarized|rejected], created_at)`
  - `manual_summaries(manual_id, overview, repair_steps jsonb, parts jsonb, safety jsonb, codes jsonb, test_values jsonb, updated_at)`
  - Policies: insert for authenticated users; select of rows for everyone only when `status='summarized'`; file download via short signed URLs for signed-in users only (copyright – the PDF itself is not public).
- Auth: Supabase Auth, email + password (or magic link). Only the publishable/anon key goes in the site. The service_role key never touches the repo or the browser.
- Upload page `/manuals/upload/` (small JS, supabase-js from CDN).
- Summaries – **no paid API**: an agent run (on demand, or a scheduled routine) lists `status='pending'`, downloads the file, `pdftotext` (OCR with tesseract for scans), writes a structured summary in Hebrew (overview, repair steps, parts, safety, linked codes, test values like resistances), upserts `manual_summaries`, flips status, and triggers a site rebuild. The build pulls summaries with the anon key and renders `/manuals/<brand>/<model>/`. Codes found in a manual are cross-checked against `data/codes`; new codes are added only with the manual as source.

## 6. Phase 3 – community

- **Giscus** (GitHub Discussions backend, free, no server) on code and symptom pages: "worked for me / didn't work" comments per page, mapped by pathname.
- A Discussions category per appliance for open questions. Moderation through GitHub.
- Later: "fix confirmed" counts fed back into cause ranking (counted at build time via GitHub GraphQL with the Actions token).

## 7. Known gaps (phase 1)

- Fridge codes: Samsung and LG only. Oven / microwave: symptom pages only, no codes.
- Whirlpool: US front-load list only; European Whirlpool (sold in Israel) missing.
- Siemens washers, Bosch dryers and fridges missing.
- Electra AC codes from a third-party Israeli HVAC site; official tech guide not parsed. Beko and most Miele codes are community-sourced (marked).
- Indesit list also used for Hotpoint (Hotpoint pages did not render).
- Model search matches series text only; no model→board/part mapping yet.

### Test-mode diagrams (`panels`)
Each test-mode record may carry `panels: [...]`. `scripts/panel_svg.py` turns each one into an inline SVG at build time (no images copied from anywhere):
```
{"title": "...", "kind": "panel" | "remote", "display": true,
 "knob": {"label": "Program", "positions": ["Off", "1", "2"]},   # optional rotary selector
 "buttons": ["Power", "Temp", "Spin"],                            # labels as printed, physical order
 "steps": [{"press": ["Spin", "Temp"], "hold": "3 שנ'", "knob": "Off", "turn": "R"|"L", "times": 2, "text": "..."}]}
```
Pressed buttons are highlighted with step badges; hold time / repeat count is shown under the button; the knob gets a pointer and turn arrows. Colours come from CSS variables (`--pnl-*`) so light/dark both work. The page always states that the layout is schematic and the printed label is what counts.
Web-researched procedures live in `scripts/seed/testmodes_web.py` (TM_WEB) and are merged with the manual ones by `seed_manuals.py`. Confidence: `official` (manufacturer tech sheet), `service-manual`, `community` (two or more independent sources that agree).
`scripts/linkcheck.py` checks internal links in dist/.
