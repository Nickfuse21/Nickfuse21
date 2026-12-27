"""The strip that changes by itself: a year of contributions and the last things shipped.

Runs every day in Actions with nothing but the standard library. Numbers come from
the GitHub API, the shipped list from docs/updates.json, letters from glyphs.json.
"""
import json
import os
import urllib.request
from datetime import date, datetime
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
G = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
INK, BG, RED, MUTE, RULE = "#0b0b0b", "#efece6", "#e03c0f", "#625d54", "#d2ccc0"
NAMES = {"OCR-PILOT": "OCR Pilot", "SpecRAG-i": "SpecRAG", "autonomous-retail-loss-prevention-intelligence-platform": "Retail Loss Prevention",
         "autonomous-ai-ops-manager": "Ops Manager", "SanskritRAG": "SanskritRAG", "sack-detection-and-counting-yolov8": "Sack counter",
         "multilabel-image-classification-pytorch": "Catalog tagger", "cost-sensitive-fraud-detection": "Fraud Decisions",
         "EMPLOYEE-MANAGEMENT-SYSTEM-EMS-": "Employee management"}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-live"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    c = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in c["weeks"]]
    return c["totalContributions"], weeks


def shipped():
    up = json.loads((ROOT / "docs/updates.json").read_text(encoding="utf-8"))
    last = [(max(v, key=when), k) for k, v in up.items() if v]
    last.sort(key=lambda x: when(x[0]), reverse=True)
    return [(NAMES.get(k, k.strip("-")), e["title"], when(e)) for e, k in last[:3]]


def when(e):
    return datetime.fromisoformat(e["date"].replace("Z", "+00:00"))


def nice(d):
    return f"{d.day} {d:%b}"


def width(s, size, w):
    return sum(G[str(w)].get(c, G[str(w)][" "])[0] for c in s) * size / 1000


class Strip:
    def __init__(self):
        self.defs, self.css = {}, []

    def text(self, x, y, s, size, fill, w, anchor="start"):
        if anchor == "end":
            x -= width(s, size, w)
        out, a = "", 0
        for c in s:
            adv, d = G[str(w)].get(c, G[str(w)][" "])
            if d:
                i = self.defs.setdefault((w, c), (f"g{len(self.defs)}", d))[0]
                out += f'<use href="#{i}" x="{a}"/>'
            a += adv
        return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size / 1000:.4f})">{out}</g>'

    def wrap(self, s, size, w, maxw):
        out = [""]
        for word in s.split():
            t = (out[-1] + " " + word).strip()
            if out[-1] and width(t, size, w) > maxw:
                out.append(word)
            else:
                out[-1] = t
        return out

    def number(self, x, y, n, size):
        """Digits that roll to the value and stay, once per loop."""
        s, o = f"{n:,}", f'<clipPath id="n"><rect x="{x - 10}" y="{y - size * .74:.0f}" width="900" height="{size * .79:.0f}"/></clipPath><g clip-path="url(#n)">'
        for i, c in enumerate(s):
            if c.isdigit():
                k, end = int(c), 1000
                h = size
                self.css.append(f"@keyframes d{i}{{0%,3%{{transform:translateY({(k + 10) * h:.0f}px)}}{18 + i * 4}%,{end / 10:.0f}%{{transform:none}}}}.d{i}{{animation:d{i} 16s cubic-bezier(.16,.8,.2,1) -5s infinite}}")
                col = "".join(self.text(x, y - (k + 10 - j) * h, str(j % 10), size, INK, 760) for j in range(k + 11))
                o += f'<g class="d{i}">{col}</g>'
            else:
                o += self.text(x, y, c, size, INK, 760)
            x += width(c, size, 760) - size * .03
        return o + "</g>", x

    def svg(self, w, h, body, label):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.defs.values())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, quote=True)}">'
                f'<title>{escape(label)}</title><style>{"".join(self.css)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
                f'<defs>{defs}</defs><rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>\n')


def render(total, weeks, ship, m):
    W, p = (600, 28) if m else (1200, 48)
    s, o = Strip(), ""
    size = 150 if m else 190
    ny = 150 if m else 184
    num, _ = s.number(p - 6, ny, total, size)
    o += num + s.text(p, ny + (48 if m else 54), "contributions in the last year", 27, MUTE, 440)
    # shipped list
    lx, y = (p, 0) if m else (600, 66)
    base = 520 if m else 560
    if m:
        y = base + 86
    o += s.text(lx, y, "Last shipped", 25, RED, 640)
    y += 14
    for i, (name, title, d) in enumerate(ship):
        o += f'<rect x="{lx}" y="{y}" width="{W - p - lx}" height="1.5" fill="{RULE}"/>'
        # a marker runs down the list
        a, b = 6 + i * 30, 6 + (i + 1) * 30
        s.css.append(f"@keyframes l{i}{{0%,{a}%{{transform:scaleX(0);opacity:1}}{a + 14}%,{b}%{{transform:none;opacity:1}}{b + 4}%,100%{{transform:none;opacity:0}}}}"
                     f".l{i}{{transform-origin:{lx}px 0;animation:l{i} 12s cubic-bezier(.6,0,.2,1) infinite both}}")
        o += f'<rect class="l{i}" x="{lx}" y="{y - 1}" width="{W - p - lx}" height="3.5" fill="{RED}" opacity="0"/>'
        o += s.text(lx, y + 36, name, 25, INK, 640) + s.text(W - p, y + 36, nice(d), 23, MUTE, 440, "end")
        lines = s.wrap(title, 23, 440, W - p - lx)[:2]
        for j, l in enumerate(lines):
            o += s.text(lx, y + 67 + j * 29, l, 23, MUTE, 440)
        y += (124 if m else 90) if len(lines) > 1 else (100 if m else 90)
        y += 8 if not m and len(lines) > 1 else 0
    H = int(y + 24) if m else base + 74
    # a year, week by week
    n, span = len(weeks), W - 2 * p
    st = span / n
    top = max(v for _, v in weeks) or 1
    room = 190 if m else 176
    for i, (d, v) in enumerate(weeks):
        h = 3 if not v else 8 + (room - 8) * (v / top) ** .6
        x = p + i * st
        last = i == n - 1
        o += f'<g class="b" style="animation-delay:{-9 + i * .045:.2f}s"><rect x="{x:.1f}" y="{base - h:.1f}" width="{st - (3 if m else 5):.1f}" height="{h:.1f}" fill="{RED if last else INK}"/></g>'
    s.css.append(f"@keyframes b{{0%{{transform:scaleY(.02)}}10%{{transform:none}}52%{{transform:none}}58%{{transform:scaleY(.72)}}66%,96%{{transform:none}}100%{{transform:scaleY(.02)}}}}"
                 f".b{{transform-origin:0 {base}px;animation:b 14s cubic-bezier(.3,0,.1,1) infinite both}}")
    o += f'<rect x="{p}" y="{base + 5}" width="{span}" height="1.5" fill="{INK}"/>'
    f = date.fromisoformat(weeks[0][0])
    o += s.text(p, base + 38, f"{f:%b %Y}", 22, MUTE, 440) + s.text(W - p, base + 38, "this week", 22, RED, 640, "end")
    label = f"{total:,} contributions in the last year. Last shipped: " + "; ".join(f"{a}, {t}" for a, t, _ in ship) + "."
    return s.svg(W, H, o, label)


def main():
    total, weeks = fetch(os.environ.get("LOGIN", "Nickfuse21"), os.environ["GITHUB_TOKEN"])
    ship = shipped()
    out = ROOT / "assets" / "p"
    out.mkdir(parents=True, exist_ok=True)
    for m in (False, True):
        (out / f"live{'-m' if m else ''}.svg").write_text(render(total, weeks, ship, m), encoding="utf-8")
    print("ok", total, len(weeks))


if __name__ == "__main__":
    main()
