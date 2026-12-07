"""Generate iMessage-style bubble SVGs from tools/bubbles.json.

Usage (from the repo root):  python tools/make_bubbles.py
Edit the text in bubbles.json, run this, and commit the files in assets/bubbles/.
"""
import json, os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "bubbles")
FONT = '-apple-system,"Helvetica Neue","Segoe UI",Arial,sans-serif'
BLUE, GRAY, GRAY_DARK = "#1d8af5", "#e9e9eb", "#3a3a3c"
FS, LH, PX, PY_, MAXW = 15, 20, 14, 9, 430


def text_width(s):
    w = 0
    for ch in s:
        w += 4.2 if ch in "il.,'|!:;" else 9.5 if ch.isupper() or ch in "mwMW" else 7.6
    return w


def wrap(text):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if cur and text_width(trial) > MAXW - 2 * PX:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def bubble(text, side, tail_on=True, dark=False):
    lines = wrap(text)
    w = round(max(text_width(l) for l in lines) + 2 * PX)
    h = len(lines) * LH + 2 * PY_
    fill, color = (BLUE, "#fff") if side == "right" else ((GRAY_DARK, "#fff") if dark else (GRAY, "#111"))
    if side == "right":
        x0 = 0
        tail = f"M{w-12},{h-16} C{w-10},{h-4} {w-4},{h} {w+7},{h} C{w},{h-3} {w},{h-9} {w},{h-18} Z"
    else:
        x0 = 7
        tail = f"M{x0+12},{h-16} C{x0+10},{h-4} {x0+4},{h} {x0-7},{h} C{x0},{h-3} {x0},{h-9} {x0},{h-18} Z"
    tspans = "".join(
        f'<tspan x="{x0+PX}" y="{PY_ + LH*(i+1) - 5}">{escape(l)}</tspan>' for i, l in enumerate(lines)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+7}" height="{h}" viewBox="0 0 {w+7} {h}">'
        f'<rect x="{x0}" y="0" width="{w}" height="{h}" rx="18" fill="{fill}"/>' + (f'<path d="{tail}" fill="{fill}"/>' if tail_on else '') +
        f'<text font-family={FONT!r} font-size="{FS}" fill="{color}">{tspans}</text></svg>'
    )


def typing(dark=False):
    gray = GRAY_DARK if dark else GRAY
    dot = "#9a9aa0" if dark else "#8e8e93"
    dots = "".join(
        f'<circle cx="{22+i*12}" cy="19" r="4.5" fill="{dot}" style="animation-delay:{i*0.2}s"/>' for i in range(3)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="73" height="38" viewBox="0 0 73 38">'
        "<style>circle{animation:d 1.2s infinite}@keyframes d{0%,60%,100%{opacity:.35}30%{opacity:1}}</style>"
        f'<rect x="7" y="0" width="66" height="38" rx="19" fill="{gray}"/>'
        f'<circle cx="7" cy="34" r="5" fill="{gray}"/><circle cx="2" cy="37" r="2" fill="{gray}"/>{dots}</svg>'
    )


def main():
    os.makedirs(OUT, exist_ok=True)
    data = json.load(open(os.path.join(ROOT, "tools", "bubbles.json"), encoding="utf-8"))
    for key, item in data.items():
        open(os.path.join(OUT, f"{key}-q.svg"), "w", encoding="utf-8").write(bubble(item["q"], "left"))
        open(os.path.join(OUT, f"{key}-q-dark.svg"), "w", encoding="utf-8").write(bubble(item["q"], "left", dark=True))
        for i, a in enumerate(item["a"], 1):
            open(os.path.join(OUT, f"{key}-a{i}.svg"), "w", encoding="utf-8").write(bubble(a, "right", i == len(item["a"])))
    open(os.path.join(OUT, "typing.svg"), "w", encoding="utf-8").write(typing())
    open(os.path.join(OUT, "typing-dark.svg"), "w", encoding="utf-8").write(typing(dark=True))
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
