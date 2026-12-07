"""Build assets/stack.svg and assets/stack-dark.svg: Aqua dock-style tech icons.

Edit tools/stack.json (slug = a simple-icons name, https://simpleicons.org) and run:
    python tools/make_stack.py
Icon shapes come from simple-icons (CC0) and are embedded, so the README has no
runtime dependency on an icon service.
"""
import json, os, re, urllib.request
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '"Lucida Grande","Lucida Sans Unicode","Segoe UI",Arial,sans-serif'
CDN = "https://cdn.jsdelivr.net/npm/simple-icons@13/icons/{}.svg"


def path_of(slug):
    svg = urllib.request.urlopen(CDN.format(slug)).read().decode()
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def shade(hex_, f):
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f > 0:
        r, g, b = (round(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (round(c * (1 + f)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def orb(x, g):
    return (f'<circle cx="{x}" cy="15" r="6" fill="url(#{g})" stroke="#00000055" stroke-width=".8"/>'
            f'<ellipse cx="{x}" cy="12.5" rx="3.4" ry="2" fill="#fff" opacity=".75"/>')


def render(items, dark):
    bg1, bg2 = ("#2a2a2d", "#252528") if dark else ("#f6f6f6", "#ececec")
    tb = ("#4a4a4e", "#3a3a3e", "#2e2e31") if dark else ("#f4f4f4", "#dedede", "#c9c9c9")
    text, border = ("#e6e6e8", "#4a4f58") if dark else ("#333", "#8e8e8e")
    title = "#e6e6e6" if dark else "#2f2f2f"
    shelf = ("#3a404c", "#1f232b", "#4c5566", "#7a8496") if dark else ("#ffffff", "#c9d3e3", "#a9b4c6", "#ffffff")
    n, size, gap = len(items), 64, 46
    total = n * size + (n - 1) * gap
    x0 = (900 - total) / 2
    defs, tiles, refl = [], [], []
    for i, it in enumerate(items):
        x = x0 + i * (size + gap)
        gid = f"t{i}"
        defs.append(
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{shade(it["bg"], .28)}"/><stop offset="1" stop-color="{shade(it["bg"], -.18)}"/></linearGradient>')
        tile = (
            f'<rect width="{size}" height="{size}" rx="15" fill="url(#{gid})" stroke="#00000033"/>'
            f'<g transform="translate(14 14) scale(1.5)" fill="{it["fg"]}"><path d="{it["path"]}"/></g>'
            f'<path d="M3 15 Q3 3 15 3 H49 Q61 3 61 15 V27 Q32 36 3 27 Z" fill="#fff" opacity=".28"/>'
        )
        refl.append(f'<g transform="translate({x:.1f} {58 + 2 * size + 4}) scale(1 -1)" opacity=".18">{tile}</g>')
        tiles.append(
            f'<g transform="translate({x:.1f} 58)">{tile}</g>'
            f'<text x="{x + size / 2:.1f}" y="166" text-anchor="middle" class="f" font-size="12" fill="{text}">{escape(it["label"])}</text>')
    lights = "".join(
        f'<radialGradient id="{i}" cx=".5" cy=".35" r=".65"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'
        for i, a, b in [("lr", "#ffb3ad", "#d8392e"), ("ly", "#ffe7a3", "#d9a01c"), ("lg", "#c6f2a8", "#4fa82e")])
    sx0, sx1 = x0 - 30, x0 + total + 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="190" viewBox="0 0 900 190">
<style>.f{{font-family:{FONT}}}</style>
<defs>{lights}{"".join(defs)}
<linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tb[0]}"/><stop offset=".5" stop-color="{tb[1]}"/><stop offset="1" stop-color="{tb[2]}"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shelf[0]}" stop-opacity=".95"/><stop offset="1" stop-color="{shelf[1]}" stop-opacity=".95"/></linearGradient>
<pattern id="pin" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="{bg1}"/><rect width="4" height="2" fill="{bg2}"/></pattern>
<clipPath id="w"><rect x="1" y="1" width="898" height="186" rx="8"/></clipPath>
<clipPath id="shc"><path d="M{sx0 + 16:.1f} 126 L{sx1 - 16:.1f} 126 L{sx1:.1f} 146 L{sx0:.1f} 146 Z"/></clipPath></defs>
<g clip-path="url(#w)"><rect width="900" height="190" fill="url(#pin)"/><rect width="900" height="30" fill="url(#tb)"/><rect y="30" width="900" height="1" fill="{border}"/></g>
<rect x="1.5" y="1.5" width="897" height="185" rx="8" fill="none" stroke="{border}"/>
{orb(18, "lr")}{orb(38, "ly")}{orb(58, "lg")}
<text x="450" y="20" text-anchor="middle" class="f" font-size="13" fill="{title}">Stack</text>
<path d="M{sx0 + 16:.1f} 126 L{sx1 - 16:.1f} 126 L{sx1:.1f} 146 L{sx0:.1f} 146 Z" fill="url(#sh)" stroke="{shelf[2]}"/>
<g clip-path="url(#shc)">{"".join(refl)}</g>
{"".join(tiles)}
<line x1="{sx0 + 16:.1f}" y1="126.5" x2="{sx1 - 16:.1f}" y2="126.5" stroke="{shelf[3]}" stroke-width="1.2"/>
</svg>'''


def main():
    items = json.load(open(os.path.join(ROOT, "tools", "stack.json"), encoding="utf-8"))
    for it in items:
        it["path"] = path_of(it["slug"])
    for dark, name in [(False, "stack.svg"), (True, "stack-dark.svg")]:
        open(os.path.join(ROOT, "assets", name), "w", encoding="utf-8").write(render(items, dark))
    print("wrote", [i["slug"] for i in items])


if __name__ == "__main__":
    main()
