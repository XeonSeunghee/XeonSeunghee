"""Build the window-bottom toolbar slices: assets/btn-<name>.svg and btn-<name>-dark.svg.

Each slice is 1/5 of the header width; placed side by side at width="20%" under
header.svg they form the window's bottom toolbar. Gel style matches make_contact.py.
    python tools/make_toolbar.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '"Lucida Grande","Lucida Sans Unicode","Segoe UI",Arial,sans-serif'
BUTTONS = [("about", "About", "blue"), ("stack", "Stack", "graphite"), ("projects", "Projects", "graphite"),
           ("stats", "Stats", "graphite"), ("contact", "Contact", "graphite")]
GELS = {
    "graphite": ([("#8a8a90", 0), ("#55555b", .48), ("#3a3a3f", .52), ("#6a6a70", 1)], "#2a2a2e"),
    "blue": ([("#c9e3ff", 0), ("#7fb6f5", .48), ("#3f8ce8", .52), ("#9fd0ff", 1)], "#2f63b8"),
}


def slice_svg(i, label, gel, dark):
    left = 6.5 if i == 0 else -20
    right = 173.5 if i == len(BUTTONS) - 1 else 200
    bar = ("#3b3b3f", "#28282b") if dark else ("#e9e9e9", "#c7c7c7")
    edge, hi, frame = ("#141416", .07, "#4a4f58") if dark else ("#9a9a9a", .7, "#7f8a99")
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for c, o in GELS[gel][0])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="180" height="48" viewBox="0 0 180 48">
<defs>
<linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bar[0]}"/><stop offset="1" stop-color="{bar[1]}"/></linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>
<filter id="s" x="-10%" y="-20%" width="120%" height="170%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.2" flood-opacity=".35"/></filter>
<clipPath id="c"><rect x="{left}" y="-30" width="{right - left}" height="76" rx="8"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect x="-30" y="0" width="240" height="48" fill="url(#tb)"/>
<rect x="-30" y="0" width="240" height="1" fill="{edge}"/><rect x="-30" y="1" width="240" height="1" fill="#fff" opacity="{hi}"/></g>
<rect x="{left}" y="-30" width="{right - left}" height="75.5" rx="8" fill="none" stroke="{frame}"/>
<rect x="24" y="8" width="132" height="28" rx="14" fill="url(#g)" stroke="{GELS[gel][1]}" filter="url(#s)"/>
<rect x="31" y="9.5" width="118" height="11" rx="5.5" fill="#fff" opacity=".42"/>
<text x="90" y="27" text-anchor="middle" font-family={FONT!r} font-size="13" font-weight="700" fill="#fff" stroke="#00000040" stroke-width=".6" paint-order="stroke">{label}</text>
</svg>'''


def main():
    out = os.path.join(ROOT, "assets")
    for i, (name, label, gel) in enumerate(BUTTONS):
        for dark, suffix in [(False, ""), (True, "-dark")]:
            open(os.path.join(out, f"btn-{name}{suffix}.svg"), "w", encoding="utf-8").write(slice_svg(i, label, gel, dark))
    print("ok")


if __name__ == "__main__":
    main()
