# FixBase

מאגר קודי תקלה ותקלות נפוצות למכשירי חשמל ביתיים, לטכנאים.
Live: https://knigstone-max.github.io/fixbase/

- `data/` – מקור האמת (JSON). כל שינוי בתוכן נעשה כאן.
- `scripts/seed/` – סקריפטים שמייצרים את `data/` (קודים, תקלות).
- `build.py` – בונה אתר סטטי ל-`dist/` (Python stdlib בלבד).
- `static/` – CSS, JS, MiniSearch (MIT), service worker.
- `docs/ARCHITECTURE.md` – מבנה, סכמה, ותוכנית לשלבים 2–3.

```bash
python3 scripts/seed/seed_codes.py && python3 scripts/seed/seed_symptoms.py   # optional: regenerate data/
BASE_PATH=/fixbase python3 build.py
python3 -m http.server -d dist 8000   # local preview with BASE_PATH=""
```

push ל-main בונה ומפרסם ל-GitHub Pages.

המידע באתר לעזרה בלבד. עבודה על מכשירים מחייבת ניתוק חשמל ומים, וחלק מהעבודות (גז, קירור, מתח גבוה) רק לטכנאי מוסמך.
