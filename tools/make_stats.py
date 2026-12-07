"""Build assets/stats.svg and assets/stats-dark.svg from the GitHub API.

Runs in GitHub Actions (.github/workflows/stats.yml) with GITHUB_TOKEN.
Locally:  GITHUB_TOKEN=$(gh auth token) python tools/make_stats.py
Only public, non-fork repositories are counted for stars and languages.
"""
import json, os, urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("STATS_USER", "XeonSeunghee")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '"Lucida Grande","Lucida Sans Unicode","Segoe UI",Arial,sans-serif'
QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
    contributionsCollection { totalCommitContributions totalPullRequestContributions totalIssueContributions }
    followers { totalCount }
  }
}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def summarize(u):
    repos = u["repositories"]
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size, color = langs.get(n, (0, e["node"]["color"] or "#999"))
            langs[n] = (size + e["size"], color)
    total = sum(s for s, _ in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:5]
    c = u["contributionsCollection"]
    return {
        "rows": [
            ("Public repos", repos["totalCount"]),
            ("Stars earned", sum(r["stargazerCount"] for r in repos["nodes"])),
            ("Commits (last year)", c["totalCommitContributions"]),
            ("Pull requests", c["totalPullRequestContributions"]),
            ("Issues", c["totalIssueContributions"]),
            ("Followers", u["followers"]["totalCount"]),
        ],
        "langs": [(n, s / total, col) for n, (s, col) in top],
    }


def orb(x, g):
    return (f'<circle cx="{x}" cy="15" r="6" fill="url(#{g})" stroke="#00000055" stroke-width=".8"/>'
            f'<ellipse cx="{x}" cy="12.5" rx="3.4" ry="2" fill="#fff" opacity=".75"/>')


def render(s, dark):
    bg1, bg2 = ("#2a2a2d", "#252528") if dark else ("#f6f6f6", "#ececec")
    tb = ("#4a4a4e", "#3a3a3e", "#2e2e31") if dark else ("#f4f4f4", "#dedede", "#c9c9c9")
    text, sub, line, border = ("#f2f2f4", "#9a9aa0", "#3a3a3e", "#4a4f58") if dark else ("#222", "#777", "#dcdcdc", "#8e8e8e")
    title = "#e6e6e6" if dark else "#2f2f2f"
    rows = "".join(
        f'<text x="40" y="{78 + i*24}" class="f" font-size="13" fill="{sub}">{escape(k)}</text>'
        f'<text x="330" y="{78 + i*24}" class="f" font-size="13" font-weight="700" fill="{text}" text-anchor="end">{v:,}</text>'
        for i, (k, v) in enumerate(s["rows"])
    )
    x, bar = 400, ""
    for n, p, col in s["langs"]:
        w = 460 * p
        bar += f'<rect x="{x:.1f}" y="70" width="{w:.1f}" height="12" fill="{col}"/>'
        x += w
    legend = "".join(
        f'<circle cx="{410 + (i % 2) * 230}" cy="{112 + (i // 2) * 26}" r="5" fill="{col}"/>'
        f'<text x="{422 + (i % 2) * 230}" y="{116 + (i // 2) * 26}" class="f" font-size="13" fill="{text}">{escape(n)} '
        f'<tspan fill="{sub}">{p*100:.1f}%</tspan></text>'
        for i, (n, p, col) in enumerate(s["langs"])
    )
    lights = "".join(
        f'<radialGradient id="{i}" cx=".5" cy=".35" r=".65"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'
        for i, a, b in [("lr", "#ffb3ad", "#d8392e"), ("ly", "#ffe7a3", "#d9a01c"), ("lg", "#c6f2a8", "#4fa82e")]
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="232" viewBox="0 0 900 232">
<style>.f{{font-family:{FONT}}}</style>
<defs>{lights}
<linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tb[0]}"/><stop offset=".5" stop-color="{tb[1]}"/><stop offset="1" stop-color="{tb[2]}"/></linearGradient>
<pattern id="pin" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="{bg1}"/><rect width="4" height="2" fill="{bg2}"/></pattern>
<clipPath id="w"><rect x="1" y="1" width="898" height="226" rx="8"/></clipPath>
<clipPath id="bar"><rect x="400" y="70" width="460" height="12" rx="6"/></clipPath></defs>
<g clip-path="url(#w)"><rect width="900" height="232" fill="url(#pin)"/><rect width="900" height="30" fill="url(#tb)"/><rect y="30" width="900" height="1" fill="{border}"/></g>
<rect x="1.5" y="1.5" width="897" height="225" rx="8" fill="none" stroke="{border}"/>
{orb(18, "lr")}{orb(38, "ly")}{orb(58, "lg")}
<text x="450" y="20" text-anchor="middle" class="f" font-size="13" fill="{title}">GitHub Stats</text>
<text x="40" y="54" class="f" font-size="11" letter-spacing="2" fill="{sub}">ACTIVITY</text>
<text x="400" y="54" class="f" font-size="11" letter-spacing="2" fill="{sub}">TOP LANGUAGES · PUBLIC REPOS</text>
<line x1="370" y1="48" x2="370" y2="208" stroke="{line}"/>
{rows}
<g clip-path="url(#bar)">{bar}</g>
{legend}
</svg>'''


def main():
    s = summarize(fetch())
    for dark, name in [(False, "stats.svg"), (True, "stats-dark.svg")]:
        open(os.path.join(ROOT, "assets", name), "w", encoding="utf-8").write(render(s, dark))
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
