"""Build Aqua gel contact buttons: assets/contact-github.svg, assets/contact-email.svg.

    python tools/make_contact.py
The GitHub mark comes from simple-icons (CC0) and is embedded in the SVG.
"""
import os, re, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '"Lucida Grande","Lucida Sans Unicode","Segoe UI",Arial,sans-serif'
GITHUB = re.search(r'<path d="([^"]+)"', urllib.request.urlopen(
    "https://cdn.jsdelivr.net/npm/simple-icons@13/icons/github.svg").read().decode()).group(1)
# simple envelope on a 24x24 grid
MAIL = "M2 5h20v14H2z M3.5 6.5 12 13l8.5-6.5"

GELS = {
    "graphite": [("#8a8a90", 0), ("#55555b", .48), ("#3a3a3f", .52), ("#6a6a70", 1)],
    "blue": [("#c9e3ff", 0), ("#7fb6f5", .48), ("#3f8ce8", .52), ("#9fd0ff", 1)],
}


def button(label, icon, gel, filled_icon=True, w=172):
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for c, o in GELS[gel])
    stroke = "#2a2a2e" if gel == "graphite" else "#2f63b8"
    glyph = (f'<path d="{icon}" fill="#fff"/>' if filled_icon
             else f'<path d="{icon}" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w + 8}" height="48" viewBox="0 0 {w + 8} 48">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>
<filter id="s" x="-10%" y="-20%" width="120%" height="160%"><feDropShadow dx="0" dy="2" stdDeviation="1.6" flood-opacity=".35"/></filter></defs>
<rect x="4" y="4" width="{w}" height="38" rx="19" fill="url(#g)" stroke="{stroke}" filter="url(#s)"/>
<rect x="12" y="6" width="{w - 16}" height="15" rx="7.5" fill="#fff" opacity=".42"/>
<g transform="translate(26 13) scale(.83)">{glyph}</g>
<text x="{(w + 8) / 2 + 12}" y="28.5" text-anchor="middle" font-family={FONT!r} font-size="15" font-weight="700" fill="#fff" stroke="#00000040" stroke-width=".6" paint-order="stroke">{label}</text>
</svg>'''


def main():
    out = os.path.join(ROOT, "assets")
    open(os.path.join(out, "contact-github.svg"), "w", encoding="utf-8").write(button("GitHub", GITHUB, "graphite"))
    open(os.path.join(out, "contact-email.svg"), "w", encoding="utf-8").write(button("Email", MAIL, "blue", filled_icon=False))
    print("ok")


if __name__ == "__main__":
    main()
