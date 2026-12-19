"""Daily live-stats tile for the profile README.

Reads public GitHub data for the profile owner through the GraphQL API
(GITHUB_TOKEN from Actions) and writes assets/live.svg in the bento style.
Run locally with --demo to render sample numbers.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bento import AC, FG, INK, LINE, MU, OK, SANS, SERIF, MONO, TILE, svg  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "live.svg"
LANG_COLORS = ["#C8A878", "#F1EFEA", "#9AA0AB", "#5FD39A", "#D29922", "#4A4F5A"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } }
      restrictedContributionsCount
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name pushedAt stargazerCount description
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
    followers { totalCount }
  }
}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    u = data["data"]["user"]
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        if repo["name"].lower() == login.lower():
            continue
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    repos = [r for r in u["repositories"]["nodes"] if r["name"].lower() != login.lower()]
    return dict(
        total=cc["contributionCalendar"]["totalContributions"],
        days=[d["contributionCount"] for d in days][-91:],
        repos=u["repositories"]["totalCount"] - (1 if any(r["name"].lower() == login.lower() for r in u["repositories"]["nodes"]) else 0),
        stars=sum(r["stargazerCount"] for r in repos),
        langs=sorted(langs.items(), key=lambda kv: -kv[1])[:5],
        last=dict(name=repos[0]["name"], at=repos[0]["pushedAt"]) if repos else None,
        streak=streak([d["contributionCount"] for d in days]),
    )


def streak(counts):
    s = 0
    for i, c in enumerate(reversed(counts)):
        if c > 0:
            s += 1
        elif i == 0:
            continue  # today may still be empty
        else:
            break
    return s


def ago(iso):
    d = datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))
    h = int(d.total_seconds() // 3600)
    if h < 1:
        return "just now"
    if h < 24:
        return f"{h} hour{'s' if h != 1 else ''} ago"
    days = h // 24
    return f"{days} day{'s' if days != 1 else ''} ago"


def pretty(name):
    return name.strip("-_")[:34]


def render(s):
    w = 386
    # tile 1: contributions + 13-week activity strip
    mx = max(s["days"]) or 1
    cells = ""
    for i, c in enumerate(s["days"]):
        col, row = divmod(i, 7)
        op = 0.12 if c == 0 else 0.35 + 0.65 * c / mx
        fill = LINE if c == 0 else AC
        cells += (f'<rect class="u" style="animation-delay:{i * .008:.3f}s" x="{32 + col * 25}" y="{178 + row * 14}" width="21" height="10" rx="2" '
                  f'fill="{fill}" fill-opacity="{1 if c == 0 else op:.2f}"/>')
    t1 = f'''
  <rect width="{w}" height="300" rx="28" fill="{TILE}"/>
  <text x="32" y="58" font-family="{SANS}" font-size="20" fill="{MU}">Contributions, last 12 months</text>
  <text x="30" y="138" font-family="{SERIF}" font-size="76" fill="{FG}">{s['total']:,}</text>
  {cells}'''
    # tile 2: languages
    tot = sum(v for _, v in s["langs"]) or 1
    x, bar, leg = 32, "", ""
    for i, (n, v) in enumerate(s["langs"]):
        bw = (w - 64) * v / tot
        bar += f'<rect class="grow" style="animation-delay:{i * .15}s" x="{x:.1f}" y="104" width="{max(bw - 3, 2):.1f}" height="14" rx="3" fill="{LANG_COLORS[i]}"/>'
        x += bw
        ly = 156 + i * 26
        leg += (f'<rect x="32" y="{ly - 10}" width="10" height="10" rx="2" fill="{LANG_COLORS[i]}"/>'
                f'<text x="52" y="{ly}" font-family="{SANS}" font-size="17" fill="{FG}">{escape(n)}</text>'
                f'<text x="{w - 32}" y="{ly}" text-anchor="end" font-family="{SANS}" font-size="17" fill="{MU}">{v / tot * 100:.0f}%</text>')
    t2 = f'''<g transform="translate({w + 21} 0)">
  <rect width="{w}" height="300" rx="28" fill="{TILE}"/>
  <text x="32" y="58" font-family="{SANS}" font-size="20" fill="{MU}">Languages across repos</text>
  {bar}{leg}</g>'''
    # tile 3: last shipped + small numbers
    last = s["last"]
    lname = escape(pretty(last["name"])) if last else "—"
    lago = ago(last["at"]) if last else ""
    t3 = f'''<g transform="translate({2 * (w + 21)} 0)">
  <rect width="{w}" height="300" rx="28" fill="{AC}"/>
  <circle cx="{w - 40}" cy="50" r="7" fill="{INK}"/><circle class="ping" cx="{w - 40}" cy="50" r="7" fill="{INK}"/>
  <text x="32" y="58" font-family="{SANS}" font-size="20" fill="{INK}" fill-opacity=".75">Last pushed</text>
  <text x="30" y="108" font-family="{SERIF}" font-size="{32 if len(lname) < 20 else 25}" fill="{INK}">{lname}</text>
  <text x="32" y="140" font-family="{SANS}" font-size="18" fill="{INK}" fill-opacity=".75">{lago}</text>
  <line x1="32" y1="176" x2="{w - 32}" y2="176" stroke="{INK}" stroke-opacity=".25"/>
  <text x="32" y="236" font-family="{SERIF}" font-size="48" fill="{INK}">{s['repos']}</text>
  <text x="32" y="266" font-family="{SANS}" font-size="16" fill="{INK}" fill-opacity=".75">public repos</text>
  <text x="150" y="236" font-family="{SERIF}" font-size="48" fill="{INK}">{s['stars']}</text>
  <text x="150" y="266" font-family="{SANS}" font-size="16" fill="{INK}" fill-opacity=".75">stars</text>
  <text x="250" y="236" font-family="{SERIF}" font-size="48" fill="{INK}">{s['streak']}</text>
  <text x="250" y="266" font-family="{SANS}" font-size="16" fill="{INK}" fill-opacity=".75">day streak</text></g>'''
    stamp = datetime.now(timezone.utc).strftime("%d %b %Y")
    foot = f'<text x="1200" y="318" text-anchor="end" font-family="{MONO}" font-size="13" fill="{MU}">updated daily · {stamp}</text>'
    return svg(1200, 341, t1 + t2 + t3 + foot,
               f"Live stats: {s['total']} contributions in the last year, {s['repos']} public repos, last pushed {lname} {lago}.")


def main():
    if "--demo" in sys.argv:
        import random
        random.seed(3)
        s = dict(total=412, days=[random.choice([0, 0, 1, 2, 3, 5, 8]) for _ in range(91)], repos=23, stars=8,
                 langs=[("Python", 52), ("TypeScript", 21), ("HTML", 14), ("JavaScript", 9), ("Jupyter Notebook", 4)],
                 last=dict(name="SpecRAG-i", at="2026-12-18T10:00:00Z"), streak=6)
    else:
        s = fetch(os.environ.get("LOGIN", "Nickfuse21"), os.environ["GITHUB_TOKEN"])
    OUT.write_text(render(s), encoding="utf-8")
    print("ok", s["total"], s["repos"])


if __name__ == "__main__":
    main()
