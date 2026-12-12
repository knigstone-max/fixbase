"""Schematic control-panel SVG generator for FixBase test-mode procedures.

Input (testmodes.json -> "panel"):
  {"kind": "panel" | "remote",
   "knob": {"label": "Program", "positions": ["Off", "Cotton", ...]},   # optional rotary selector
   "buttons": ["Temp", "Spin", "Start/Pause"],                         # as printed, physical left->right order
   "display": true,                                                      # optional display window
   "steps": [{"press": ["Temp", "Spin"], "hold": "3 שנ'", "knob": "Off", "turn": "R", "times": 2, "text": "..."}]}
Colours come from CSS classes (pnl-*) so the diagram follows light / dark theme.
No external images; everything is drawn here."""
from html import escape as E
import re

W = 360
BTN_W, BTN_H, GAP = 76, 40, 10

def _lines(label, maxc=11):
    if len(label) <= maxc: return [label]
    for sep in ("/", " ", "-"):
        if sep in label:
            i = label.rfind(sep, 0, maxc + 1)
            if i <= 0: i = label.find(sep)
            a, b = label[:i + (1 if sep == "/" else 0)].strip(), label[i + 1:].strip()
            return [a, b[:maxc + 3]]
    return [label[:maxc], label[maxc:maxc * 2]]

def _text(x, y, label, cls, size=12, maxc=11):
    ls = _lines(label, maxc)
    d = "" if re.search("[\u0590-\u05FF]", str(label)) else ' direction="ltr"'
    fs = size if max(len(l) for l in ls) <= maxc else size - 1.5
    if len(ls) == 1:
        return f'<text x="{x}" y="{y + fs * .36:.1f}" class="{cls}" font-size="{fs}" text-anchor="middle"{d}>{E(ls[0])}</text>'
    return "".join(f'<text x="{x}" y="{y + (i - .5) * (fs + 1) + fs * .36:.1f}" class="{cls}" font-size="{fs}" text-anchor="middle"{d}>{E(l)}</text>' for i, l in enumerate(ls))

def _badge(x, y, txt):
    w = 18 if len(txt) <= 1 else 12 + 7 * len(txt)
    return f'<rect x="{x - w / 2:.1f}" y="{y - 9}" width="{w}" height="18" rx="9" class="pnl-badge"/><text x="{x}" y="{y + 4.2:.1f}" class="pnl-badge-txt" font-size="11" text-anchor="middle">{E(txt)}</text>'

def _step_refs(steps):
    """button label -> list of (step no, hold, times)"""
    ref, knob_refs, turns = {}, [], []
    for i, s in enumerate(steps, 1):
        for b in s.get("press", []):
            ref.setdefault(b, []).append((i, s.get("hold", ""), s.get("times")))
        if s.get("knob"): knob_refs.append((i, s["knob"]))
        if s.get("turn"): turns.append((i, s["turn"], s.get("times", 1)))
    return ref, knob_refs, turns

def render(panel, uid="p"):
    steps = panel.get("steps", [])
    ref, knob_refs, turns = _step_refs(steps)
    remote = panel.get("kind") == "remote"
    buttons = list(panel.get("buttons", []))
    for b in ref:                      # every pressed button must exist on the drawing
        if b not in buttons: buttons.append(b)
    knob = panel.get("knob")
    parts, y0 = [], 34
    if remote:
        cols = 2
        rw = 2 * BTN_W + GAP + 36
        x0 = (W - rw) / 2
        disp_h = 46 if panel.get("display", True) else 0
        rows = (len(buttons) + cols - 1) // cols
        body_h = 30 + disp_h + rows * (BTN_H + 26) + 14
        H = y0 + body_h + 12
        parts.append(f'<rect x="{x0}" y="{y0}" width="{rw}" height="{body_h}" rx="28" class="pnl-body"/>')
        cy = y0 + 22
        if disp_h:
            parts.append(f'<rect x="{x0 + 18}" y="{cy}" width="{rw - 36}" height="{disp_h - 10}" rx="6" class="pnl-disp"/>')
            cy += disp_h
        gx = x0 + 18
        pos = {b: (gx + (k % cols) * (BTN_W + GAP), cy + (k // cols) * (BTN_H + 26)) for k, b in enumerate(buttons)}
    else:
        kw = 120 if knob else 0
        avail = W - 24 - kw
        cols = max(1, min(len(buttons), int((avail + GAP) // (BTN_W + GAP)))) if buttons else 1
        rows = (len(buttons) + cols - 1) // cols if buttons else 0
        disp_h = 34 if panel.get("display") else 0
        grid_h = disp_h + (8 if disp_h else 0) + rows * (BTN_H + 26)
        body_h = max(grid_h + 28, 150 if knob else 0)
        H = y0 + body_h + (40 if turns else 0) + 14
        parts.append(f'<rect x="8" y="{y0}" width="{W - 16}" height="{body_h}" rx="14" class="pnl-body"/>')
        gx0 = 12 + kw + (avail - (cols * BTN_W + (cols - 1) * GAP)) / 2
        cy = y0 + 14
        if disp_h:
            parts.append(f'<rect x="{gx0}" y="{cy}" width="{cols * BTN_W + (cols - 1) * GAP}" height="{disp_h - 8}" rx="5" class="pnl-disp"/>')
            parts.append(f'<text x="{gx0 + 8}" y="{cy + 17}" class="pnl-disp-txt" font-size="11" direction="ltr">88:88</text>')
            cy += disp_h + 8
        pos = {b: (gx0 + (k % cols) * (BTN_W + GAP), cy + (k // cols) * (BTN_H + 26)) for k, b in enumerate(buttons)}
        if knob:
            import math
            kx, ky, r = 12 + kw / 2, y0 + body_h / 2 + 4, 34
            plist = knob.get("positions") or []
            target = knob_refs[-1][1] if knob_refs else knob.get("at")
            n = max(len(plist), 1)
            parts.append(f'<circle cx="{kx}" cy="{ky}" r="{r + 10}" class="pnl-knob-ring"/><circle cx="{kx}" cy="{ky}" r="{r}" class="pnl-knob{" pnl-knob-hl" if knob_refs or turns else ""}"/>')
            ang_of = {}
            for i, p in enumerate(plist[:12]):
                a = -math.pi * .8 + (1.6 * math.pi) * (i / max(n - 1, 1)) - math.pi / 2
                ang_of[p] = a
                tx, ty = kx + (r + 16) * math.cos(a), ky + (r + 16) * math.sin(a)
                on = (p == target)
                parts.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{4.5 if on else 2.5}" class="{"pnl-tick-hl" if on else "pnl-tick"}"/>')
            a = ang_of.get(target, -math.pi / 2)
            parts.append(f'<line x1="{kx}" y1="{ky}" x2="{kx + (r - 6) * math.cos(a):.1f}" y2="{ky + (r - 6) * math.sin(a):.1f}" class="pnl-pointer"/>')
            parts.append(_text(kx, ky + r + 22, knob.get("label", "Program"), "pnl-lbl", 11, 16))
            if target:
                parts.append(f'<rect x="{kx - 52}" y="{y0 + 6}" width="104" height="20" rx="10" class="pnl-hold"/>')
                parts.append(_text(kx, y0 + 16, str(target), "pnl-hold-txt", 10.5, 18))
            if knob_refs: parts.append(_badge(kx + r - 2, ky - r + 2, ",".join(str(i) for i, _ in knob_refs)))
            if turns:
                tx = 18
                ty = y0 + body_h + 24
                for i, d, times in turns:
                    arrow = "↻" if d == "R" else "↺"
                    lab = f"{i}  {arrow}{'×' + str(times) if times and times > 1 else ''}"
                    w = 30 + 8 * len(lab)
                    parts.append(f'<rect x="{tx}" y="{ty - 13}" width="{w}" height="26" rx="13" class="pnl-hl"/><text x="{tx + w / 2}" y="{ty + 5}" class="pnl-hl-txt" font-size="13" text-anchor="middle" direction="ltr">{E(lab)}</text>')
                    tx += w + 6
                    if tx > W - 60: tx, ty = 18, ty + 30
    for b, (x, y) in pos.items():
        hl = b in ref
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{BTN_W}" height="{BTN_H}" rx="9" class="{"pnl-hl" if hl else "pnl-btn"}"/>')
        parts.append(_text(x + BTN_W / 2, y + BTN_H / 2, b, "pnl-hl-txt" if hl else "pnl-btn-txt", 12))
        if hl:
            nums = ",".join(str(i) for i, _, _ in ref[b])
            parts.append(_badge(x + BTN_W - 4, y + 1, nums))
            hold = next((h for _, h, _ in ref[b] if h), "")
            times = next((t for _, _, t in ref[b] if t), None)
            lab = hold or (f"×{times}" if times else "")
            if lab:
                parts.append(f'<rect x="{x + 6:.1f}" y="{y + BTN_H + 4:.1f}" width="{BTN_W - 12}" height="17" rx="8.5" class="pnl-hold"/>')
                parts.append(f'<text x="{x + BTN_W / 2:.1f}" y="{y + BTN_H + 16.5:.1f}" class="pnl-hold-txt" font-size="10.5" text-anchor="middle" direction="rtl">{E(lab)}</text>')
    title = '<text x="{0}" y="20" class="pnl-cap" font-size="11.5" text-anchor="end" direction="ltr">לוח בקרה, סכמטי. הקובע: שמות הלחצנים</text>'.format(W - 10)
    return (f'<svg class="panel-svg" viewBox="0 0 {W} {H:.0f}" role="img" aria-labelledby="{uid}-t" xmlns="http://www.w3.org/2000/svg">'
            f'<title id="{uid}-t">תרשים לחצנים: ' + E(" ; ".join(" + ".join(s.get("press", [])) or (s.get("knob") or "") for s in steps)) + '</title>'
            + title + "".join(parts) + '</svg>')

def legend(panel):
    out = []
    for i, s in enumerate(panel.get("steps", []), 1):
        bits = []
        if s.get("knob"): bits.append(f'בורר: <b dir="ltr">{E(s["knob"])}</b>')
        if s.get("turn"): bits.append(("סיבוב ימינה" if s["turn"] == "R" else "סיבוב שמאלה") + (f' ×{s["times"]}' if s.get("times", 1) > 1 else ""))
        if s.get("press"): bits.append(" + ".join(f'<b dir="ltr">{E(b)}</b>' for b in s["press"]) + (f' ×{s["times"]}' if s.get("times") and not s.get("turn") else ""))
        if s.get("hold"): bits.append(f'החזקה {E(s["hold"])}')
        if s.get("text"): bits.append(E(s["text"]))
        out.append(f'<li><span class="sn">{i}</span> {" · ".join(bits)}</li>')
    return '<ol class="pnl-legend">' + "".join(out) + '</ol>'

if __name__ == "__main__":
    demo = {"knob": {"label": "Program", "positions": ["Off", "Cotton", "Synthetic", "Wool", "Rinse", "Spin"]},
            "buttons": ["Temp", "Spin", "Delay", "Start/Pause"], "display": True,
            "steps": [{"knob": "Off"}, {"press": ["Spin", "Start/Pause"], "hold": "3 שנ'"}, {"turn": "R", "times": 1, "text": "סיבוב אחד"}]}
    open("/tmp/panel_demo.svg", "w").write(render(demo))
    print("ok")
