"""Generate Aqua gel (early iChat style) chat bubble SVGs from tools/bubbles.json.

Usage (from the repo root):  python tools/make_bubbles.py
Edit the text in bubbles.json, run this, and commit the files in assets/bubbles/.
"""
import json, os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "bubbles")
FONT = '"Lucida Grande","Lucida Sans Unicode","Segoe UI",Arial,sans-serif'
# Aqua / early-iChat gels: (stops, outline, text color)
GELS = {
    "blue": ([("#8ec2fb", 0), ("#4f97ee", .48), ("#2a77dc", .52), ("#5ea6f5", 1)], "#1f5bb0", "#fff"),
    "white": ([("#ffffff", 0), ("#f1f1f1", .48), ("#dedede", .52), ("#f7f7f7", 1)], "#9a9a9a", "#111"),
    "graphite": ([("#8a8a90", 0), ("#55555b", .48), ("#3a3a3f", .52), ("#6a6a70", 1)], "#1f1f22", "#fff"),
}
FS, LH, PX, PY_, MAXW = 15, 20, 14, 9, 430


def text_width(s):
    w = 0
    for ch in s:
        w += 4.2 if ch in "il.,'|!:;" else 9.5 if ch.isupper() or ch in "mwMW" else 7.6
    return w * 1.06  # Lucida Grande runs a little wider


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


def gel_svg(width, height, shape, gel, inner):
    """Wrap a bubble shape in an Aqua gel: outline, gradient, gloss, soft shadow."""
    stops, outline, _ = GELS[gel]
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for c, o in stops)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height + 5}" viewBox="0 -1 {width} {height + 5}">'
        f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{height}">{st}</linearGradient>'
        f'<filter id="s" x="-5%" y="-10%" width="110%" height="140%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.2" flood-opacity=".3"/></filter></defs>'
        f'<g filter="url(#s)" fill="{outline}" stroke="{outline}" stroke-width="2" stroke-linejoin="round">{shape}</g>'
        f'<g fill="url(#g)">{shape}</g>{inner}</svg>'
    )


def bubble(text, side, tail_on=True, dark=False):
    lines = wrap(text)
    w = round(max(text_width(l) for l in lines) + 2 * PX)
    h = len(lines) * LH + 2 * PY_
    gel = "blue" if side == "right" else ("graphite" if dark else "white")
    color = GELS[gel][2]
    if side == "right":
        x0 = 1
        tail = f"M{x0+w-12},{h-16} C{x0+w-10},{h-4} {x0+w-4},{h} {x0+w+7},{h} C{x0+w},{h-3} {x0+w},{h-9} {x0+w},{h-18} Z"
    else:
        x0 = 8
        tail = f"M{x0+12},{h-16} C{x0+10},{h-4} {x0+4},{h} {x0-7},{h} C{x0},{h-3} {x0},{h-9} {x0},{h-18} Z"
    shape = f'<rect x="{x0}" y="0" width="{w}" height="{h}" rx="{min(18, h / 2)}"/>' + (f'<path d="{tail}"/>' if tail_on else "")
    gloss = f'<rect x="{x0 + 7}" y="2" width="{w - 14}" height="{h * .34:.1f}" rx="{min(8, h * .17):.1f}" fill="#fff" opacity=".32"/>'
    shadow = ' stroke="#00000059" stroke-width=".8" paint-order="stroke"' if color == "#fff" else ""
    tspans = "".join(
        f'<tspan x="{x0+PX}" y="{PY_ + LH*(i+1) - 5}">{escape(l)}</tspan>' for i, l in enumerate(lines)
    )
    text_el = f'<text font-family={FONT!r} font-size="{FS}" fill="{color}"{shadow}>{tspans}</text>'
    return gel_svg(w + 9, h, shape, gel, gloss + text_el)


def typing(dark=False):
    gel = "graphite" if dark else "white"
    dot = "#d0d0d6" if dark else "#7a7a80"
    dots = "".join(
        f'<circle class="d" cx="{23+i*12}" cy="19" r="4.5" fill="{dot}" style="animation-delay:{i*0.2}s"/>' for i in range(3)
    )
    shape = '<rect x="8" y="0" width="66" height="38" rx="19"/><circle cx="8" cy="34" r="5"/><circle cx="3" cy="37" r="2"/>'
    inner = ('<style>.d{animation:d 1.2s infinite}@keyframes d{0%,60%,100%{opacity:.35}30%{opacity:1}}</style>'
             '<rect x="15" y="2" width="52" height="16" rx="8" fill="#fff" opacity=".45"/>' + dots)
    return gel_svg(76, 38, shape, gel, inner)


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
