"""Build the iChat-style chat header: assets/chat-top.svg and chat-top-dark.svg.

Uses assets/avatar.png as the buddy icon (embedded).  python tools/make_chat_top.py
"""
import base64, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '"Lucida Grande","Lucida Sans Unicode","Segoe UI",Arial,sans-serif'
NAME, HANDLE = "HIpoHipO", "@XeonSeunghee"


def orb(x, g):
    return (f'<circle cx="{x}" cy="18" r="6" fill="url(#{g})" stroke="#00000055" stroke-width=".8"/>'
            f'<ellipse cx="{x}" cy="15.5" rx="3.4" ry="2" fill="#fff" opacity=".75"/>')


def render(avatar, dark):
    tb = ("#55555a", "#3d3d41", "#2e2e31", "#3a3a3e") if dark else ("#f7f7f7", "#e2e2e2", "#cfcfcf", "#dcdcdc")
    border, text, sub = ("#1c1c1e", "#f2f2f4", "#a0a0a6") if dark else ("#8e8e8e", "#1f1f1f", "#6a6a6a")
    lights = "".join(
        f'<radialGradient id="{i}" cx=".5" cy=".35" r=".65"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'
        for i, a, b in [("lr", "#ffb3ad", "#d8392e"), ("ly", "#ffe7a3", "#d9a01c"), ("lg", "#c6f2a8", "#4fa82e")])
    ix, iy, sz = 372, 14, 58
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="92" viewBox="0 0 900 92">
<defs>{lights}
<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tb[0]}"/><stop offset=".5" stop-color="{tb[1]}"/><stop offset=".5" stop-color="{tb[2]}"/><stop offset="1" stop-color="{tb[3]}"/></linearGradient>
<clipPath id="ic"><rect x="{ix}" y="{iy}" width="{sz}" height="{sz}" rx="11"/></clipPath>
<filter id="s" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-opacity=".35"/></filter>
</defs>
<rect x=".5" y=".5" width="899" height="86" rx="8" fill="url(#bar)" stroke="{border}"/>
<rect x="8" y="1.5" width="884" height="1" fill="#fff" opacity="{.12 if dark else .9}"/>
{orb(20, "lr")}{orb(40, "ly")}{orb(60, "lg")}
<rect x="{ix - 2}" y="{iy - 2}" width="{sz + 4}" height="{sz + 4}" rx="13" fill="#fff" filter="url(#s)"/>
<image href="data:image/png;base64,{avatar}" x="{ix}" y="{iy}" width="{sz}" height="{sz}" clip-path="url(#ic)"/>
<path d="M{ix} {iy + 11} Q{ix} {iy} {ix + 11} {iy} H{ix + sz - 11} Q{ix + sz} {iy} {ix + sz} {iy + 11} V{iy + 24} Q{ix + sz / 2} {iy + 32} {ix} {iy + 24} Z" fill="#fff" opacity=".35"/>
<text x="{ix + sz + 18}" y="{iy + 26}" font-family={FONT!r} font-size="17" font-weight="700" fill="{text}">{NAME}</text>
<text x="{ix + sz + 18}" y="{iy + 46}" font-family={FONT!r} font-size="12" fill="{sub}">{HANDLE}</text>
</svg>'''


def main():
    avatar = base64.b64encode(open(os.path.join(ROOT, "assets", "avatar.png"), "rb").read()).decode()
    for dark, suffix in [(False, ""), (True, "-dark")]:
        open(os.path.join(ROOT, "assets", f"chat-top{suffix}.svg"), "w", encoding="utf-8").write(render(avatar, dark))
    print("ok")


if __name__ == "__main__":
    main()
