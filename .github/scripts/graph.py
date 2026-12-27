"""The profile page as a commit graph that never stops moving.

Four branches run down the page: career, vision, language and decisions. Every
project is a commit on its branch, one that needs two skills is a merge, and all
of them merge into the job at the top. Each row is its own picture so that it can
carry its own link; the rows line up into one graph, and so do the pulses in it.

    python .github/scripts/graph.py          # standard library only

The top row (last thing shipped, a year of contributions) needs GITHUB_TOKEN and
is left alone without it. Actions runs this every day.
"""
import json
import math
import os
import urllib.request
from datetime import datetime
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "assets" / "graph"
G = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

# GitHub's own colours. Order of "lane": career, vision, language, decisions.
THEME = {
    "dark": dict(bg="#0d1117", ink="#f0f6fc", mute="#9198a1", line="#3d444d", soft="#212830", link="#4493f8", lane=["#3fb950", "#4493f8", "#ab7df8", "#d29922"], bad="#f85149", tint=.15, rest=.42),
    "light": dict(bg="#ffffff", ink="#1f2328", mute="#59636e", line="#d1d9e0", soft="#eff2f5", link="#0969da", lane=["#1a7f37", "#0969da", "#8250df", "#9a6700"], bad="#cf222e", tint=.1, rest=.34),
}
TOP = {False: (28, 19, 27), True: (26, 17, 25)}  # the first two rows are set larger: title, text, line height
INTRO = ("I build AI systems for work that people still do by hand.", ["Reading paperwork,", "finding the right clause,", "deciding what to do next."], "Click any row to open it.")
BRANCH = ["career", "vision", "language", "decisions"]
GAP, LOOP, DASH = 260, 4.4, 34  # px between pulses, seconds to cover that, pulse length

# key, lane, lanes merged in, title, note, text, link words, height on a wide screen
ROWS = [
    ("live", 0, [], "", "", "", "", 150),
    ("kalpit", 0, [1, 2, 3], "Kalpit Ltd", "AI Software Engineer, now", "I build LLM systems and their backend, evaluate them, and keep them running in production.", "", 152),
    ("ocr", 1, [2], "OCR Pilot", "", "Reads Indian and global paperwork, Hindi and handwriting included, and returns checked fields.", "Open the live app", 152),
    ("spec", 2, [], "SpecRAG", "", "Answers questions about 5G standards with the exact clause, or says it can't.", "See the code", 152),
    ("retail", 3, [1], "Retail Loss Prevention", "", "Ranks store alerts by the money at risk, after checking the camera against the till.", "See the code", 152),
    ("fraud", 3, [], "Fraud Decisions", "", "Weighs the chance of fraud against what each action costs, then picks the cheapest safe one.", "See the code", 152),
    ("ops", 3, [], "Ops Manager", "", "Forecasts demand for each product, spots when stock will run short and recommends one move.", "See the code", 152),
    ("sanskrit", 2, [], "SanskritRAG", "", "Answers from Sanskrit texts, with the source.", "", 58),
    ("sack", 1, [], "Sack counter", "", "Counts sacks on camera and checks the dispatch.", "", 58),
    ("tagger", 1, [], "Catalog tagger", "", "Tags product photos, asks a person when unsure.", "", 58),
    ("ems", 0, [], "Employee Management", "", "Leave, payroll and tickets in one place.", "", 58),
    ("infinity", 0, [], "Infinity Assurance", "Software Engineer, AI and ML, Mar to Jul 2026", "", "", 74),
    ("lpu", 0, [1, 2, 3], "Lovely Professional University", "B.Tech in Computer Science, 2022 to 2026", "", "", 78),
]
NAMES = {"OCR-PILOT": "OCR Pilot", "SpecRAG-i": "SpecRAG", "autonomous-retail-loss-prevention-intelligence-platform": "Retail Loss Prevention",
         "autonomous-ai-ops-manager": "Ops Manager", "SanskritRAG": "SanskritRAG", "sack-detection-and-counting-yolov8": "Sack counter",
         "multilabel-image-classification-pytorch": "Catalog tagger", "cost-sensitive-fraud-detection": "Fraud Decisions",
         "EMPLOYEE-MANAGEMENT-SYSTEM-EMS-": "Employee Management"}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount}}}}}}"""


def width(s, size, w="4"):
    return sum(G[w].get(c, G[w][" "])[0] for c in s) * size / 1000


def wrap(s, size, room, w="4"):
    out = [""]
    for word in s.split():
        t = (out[-1] + " " + word).strip()
        if out[-1] and width(t, size, w) > room:
            out.append(word)
        else:
            out[-1] = t
    return out


class Picture:
    def __init__(self, theme):
        self.t, self.defs, self.css, self.n, self.lead = THEME[theme], {}, [], 0, 0

    def text(self, x, y, s, size, fill, w="4", anchor="start"):
        x -= width(s, size, w) * {"start": 0, "middle": .5, "end": 1}[anchor]
        out, a = "", 0
        for c in s:
            adv, d = G[w].get(c, G[w][" "])
            if d:
                out += f'<use href="#{self.defs.setdefault((w, c), (f"g{len(self.defs)}", d))[0]}" x="{a}"/>'
            a += adv
        return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size / 1000:g})">{out}</g>'

    def key(self, frames, dur, delay=0., ease="linear", origin=None):
        """A looping CSS animation from {percent: css}; returns its class."""
        self.n += 1
        fr = "".join(f"{p:g}%{{{v}}}" for p, v in sorted(frames.items()))
        o = f"transform-origin:{origin[0]:g}px {origin[1]:g}px;" if origin else ""
        self.css.append(f"@keyframes k{self.n}{{{fr}}}.k{self.n}{{{o}animation:k{self.n} {dur:g}s {ease} {delay - self.lead:.2f}s infinite}}")
        return f"k{self.n}"

    def chip(self, x, y, s, col):
        w = width(s, 12, "6") + 18
        return (f'<rect x="{x + .5:.1f}" y="{y - 14.5}" width="{w:.1f}" height="21" rx="10.5" fill="{col}" fill-opacity="{self.t["tint"]}" stroke="{col}" stroke-opacity=".45"/>'
                + self.text(x + 9.5, y, s, 12, col, "6"), w + 7)

    def save(self, name, w, h, body, label):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.defs.values())
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, quote=True)}"><title>{escape(label)}</title>'
            f'<style>{"".join(self.css)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs>{defs}</defs>{body}</svg>\n', encoding="utf-8")


# What each project does, 300 x 116 --------------------------------------------
def d_ocr(p):
    """A crumpled, handwritten slip goes under a scan line; fields come out beside it."""
    t, c, T = p.t, p.t["lane"][1], 6
    hand = ["M20 30q5 -9 9 0t9 0 9 -1 8 1", "M20 46q4 -7 8 0t7 1 9 -2 8 1 9 0", "M20 62q5 -8 8 0t8 0 6 0", "M20 78q4 -8 9 0t8 -1 9 1 10 0"]
    o = f'<g transform="rotate(-4 52 58)"><path d="M10 12l12 -3 14 3 15 -3 14 3 17 -2 2 24 -3 22 3 20 -2 25 -15 3 -15 -3 -14 3 -15 -3 -13 2 -2 -24 3 -21 -3 -22z" fill="{t["soft"]}" stroke="{t["line"]}"/>'
    o += "".join(f'<path d="{d}" fill="none" stroke="{t["mute"]}" stroke-width="2.2" stroke-linecap="round"/>' for d in hand) + "</g>"
    k = p.key({0: "transform:translateY(0);opacity:0", 6: "opacity:1", 46: "transform:translateY(92px);opacity:1", 52: "transform:translateY(92px);opacity:0", 100: "transform:translateY(92px);opacity:0"}, T)
    o += f'<g class="{k}"><path d="M0 12h104" stroke="{c}" stroke-width="2"/><path d="M4 12h96v-16h-96z" fill="{c}" opacity=".14"/></g>'
    for i, (name, w) in enumerate([("Name", 74), ("Date", 52), ("Item", 88), ("Total", 40)]):
        y, a = 24 + i * 25, 12 + i * 10
        k = p.key({0: "transform:scaleX(0)", a: "transform:scaleX(0);animation-timing-function:cubic-bezier(.2,.7,.2,1)", a + 9: "transform:none", 95: "transform:none", 100: "transform:scaleX(0)"}, T, origin=(178, y))
        v = p.key({0: "stroke-dashoffset:18", a + 9: "stroke-dashoffset:18", a + 14: "stroke-dashoffset:0", 95: "stroke-dashoffset:0", 100: "stroke-dashoffset:18"}, T)
        o += p.text(128, y + 5, name, 14, t["mute"]) + f'<rect class="{k}" x="178" y="{y - 4}" width="{w}" height="8" rx="4" fill="{c}"/>'
        o += f'<path class="{v}" d="M280 {y}l4 4 8 -9" fill="none" stroke="{t["lane"][0]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="18"/>'
    return o


def d_spec(p):
    """Every clause is read; one matches and is quoted, the rest stay grey."""
    t, c, T = p.t, p.t["lane"][2], 6.5
    o, ws = "", [70, 92, 58, 84, 96, 66, 88, 74]
    for i, w in enumerate(ws):
        y, a = 10 + i * 13.4, 4 + i * 4.2
        hit = i == 4
        end = 92 if hit else a + 8
        grey, lit = f"fill:{t['line']}", f"fill:{c}"
        k = p.key({0: grey, a: grey, a + 2: lit, end: lit if hit else grey, 100: grey}, T)
        o += f'<rect class="{k}" x="6" y="{y:.1f}" width="{w}" height="6" rx="3" fill="{t["line"]}"/>'
    y = 10 + 4 * 13.4 + 3
    k = p.key({0: "stroke-dashoffset:60", 40: "stroke-dashoffset:60;animation-timing-function:cubic-bezier(.4,0,.2,1)", 50: "stroke-dashoffset:0", 92: "stroke-dashoffset:0", 100: "stroke-dashoffset:-60"}, T)
    o += f'<path class="{k}" d="M106 {y:.1f}h42" fill="none" stroke="{c}" stroke-width="2" stroke-dasharray="60"/>'
    k = p.key({0: "opacity:0;transform:translateX(-8px)", 48: "opacity:0;transform:translateX(-8px);animation-timing-function:cubic-bezier(.2,.7,.2,1)", 57: "opacity:1;transform:none", 92: "opacity:1;transform:none", 100: "opacity:0;transform:none"}, T)
    o += f'<g class="{k}"><path d="M152 {y - 35:.1f}v70" stroke="{c}" stroke-width="3"/>' + p.text(166, y - 15, "Clause found", 14, t["ink"], "6") + p.text(166, y + 6, "quoted word for", 14, t["mute"]) + p.text(166, y + 25, "word, with number", 14, t["mute"]) + "</g>"
    return o


def d_retail(p):
    """Alerts arrive in any order and sort themselves by the money at risk."""
    t, c, T = p.t, p.t["lane"][3], 7
    o = p.text(6, 14, "Alerts, by money at risk", 13, t["mute"])
    for i, (w, rank) in enumerate([(96, 2), (214, 0), (52, 3), (152, 1)]):
        a, b = 28 + i * 23, 28 + rank * 23
        k = p.key({0: f"transform:translateY({a}px)", 22 + i * 3: f"transform:translateY({a}px);animation-timing-function:cubic-bezier(.6,0,.2,1)", 38 + i * 3: f"transform:translateY({b}px)", 90: f"transform:translateY({b}px);animation-timing-function:cubic-bezier(.6,0,.2,1)", 100: f"transform:translateY({a}px)"}, T)
        g = p.key({0: f"fill:{t['line']}", 44: f"fill:{t['line']}", 50: f"fill:{c if rank == 0 else t['mute']}", 90: f"fill:{c if rank == 0 else t['mute']}", 100: f"fill:{t['line']}"}, T)
        o += f'<g class="{k}" transform="translate(0 {b})">' + p.text(6, 11, "₹", 14, t["ink"] if rank == 0 else t["mute"], "6") + f'<rect class="{g}" x="24" width="{w}" height="13" rx="3" fill="{t["line"]}"/></g>'
    k = p.key({0: "opacity:0", 50: "opacity:0", 56: "opacity:1", 90: "opacity:1", 96: "opacity:0", 100: "opacity:0"}, T)
    return o + f'<g class="{k}">' + p.text(248, 39, "first", 14, c, "6") + "</g>"


def d_fraud(p):
    """Payments run in; each leaves by the exit that costs least."""
    t, T = p.t, 6.6
    ys, cols = [18, 58, 98], [t["lane"][0], t["lane"][3], t["bad"]]
    o = f'<path d="M4 58h92" stroke="{t["line"]}" stroke-width="2"/>'
    for y, col, name in zip(ys, cols, ["Let it through", "Ask a person", "Block"]):
        o += f'<path d="M96 58C140 58 132 {y} 178 {y}" fill="none" stroke="{t["line"]}" stroke-width="2"/>' + p.text(196, y + 5, name, 14, t["ink"])
        o += f'<circle cx="182" cy="{y}" r="4" fill="{col}"/>'
    for i, e in enumerate([0, 2, 0, 1, 0, 1]):
        y, col, L = ys[e], cols[e], 184 + (0 if e == 1 else 14)
        k = p.key({0: "stroke-dashoffset:12;opacity:1", 40: f"stroke-dashoffset:{-L};opacity:1", 41: f"stroke-dashoffset:{-L};opacity:0", 100: f"stroke-dashoffset:{-L};opacity:0"}, T, -i * T / 6, "cubic-bezier(.35,.1,.5,1)")
        o += f'<path class="{k}" d="M4 58H96C140 58 132 {y} 178 {y}" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round" stroke-dasharray="1 600" stroke-dashoffset="{-60 - i * 20}"/>'
    k = p.key({0: "transform:scale(1)", 50: "transform:scale(1.14)", 100: "transform:scale(1)"}, T / 6, 0, "ease-in-out", (96, 58))
    return o + f'<circle class="{k}" cx="96" cy="58" r="11" fill="{t["bg"]}" stroke="{t["lane"][3]}" stroke-width="2.5"/><path d="M91 58h10M96 53v10" stroke="{t["lane"][3]}" stroke-width="2"/>'


def d_ops(p):
    """Past sales, a forecast that widens, and the day to reorder."""
    t, c, T = p.t, p.t["lane"][3], 7
    o = "".join(f'<path d="M4 {y}h288" stroke="{t["soft"]}"/>' for y in (20, 48, 76, 104))
    past = "M4 40L22 32 40 46 58 34 76 44 94 40 112 56 130 50 148 60"
    k = p.key({0: "stroke-dashoffset:170", 24: "stroke-dashoffset:0", 94: "stroke-dashoffset:0", 100: "stroke-dashoffset:-170"}, T)
    o += f'<path class="{k}" d="{past}" fill="none" stroke="{t["ink"]}" stroke-width="2.4" stroke-linejoin="round" stroke-dasharray="170"/>'
    k = p.key({0: "transform:scaleX(0)", 24: "transform:scaleX(0);animation-timing-function:cubic-bezier(.3,.6,.3,1)", 48: "transform:none", 94: "transform:none;opacity:1", 100: "transform:none;opacity:0"}, T, origin=(148, 60))
    o += f'<g class="{k}"><path d="M148 60C190 58 240 66 290 72V112C240 96 190 74 148 60z" fill="{c}" opacity=".18"/><path d="M148 60C196 66 240 80 290 92" fill="none" stroke="{c}" stroke-width="2.4" stroke-dasharray="6 5"/></g>'
    k = p.key({0: "opacity:0;transform:translateY(-8px)", 48: "opacity:0;transform:translateY(-8px);animation-timing-function:cubic-bezier(.2,.8,.2,1)", 56: "opacity:1;transform:none", 94: "opacity:1", 100: "opacity:0"}, T)
    r = p.key({0: "transform:scale(1);opacity:.8", 100: "transform:scale(3);opacity:0"}, 1.75, 0, "ease-out", (226, 76))
    return o + f'<g class="{k}"><path d="M226 34v36" stroke="{t["mute"]}"/>' + p.text(226, 26, "Reorder here", 14, t["ink"], "6", "middle") + f'<circle class="{r}" cx="226" cy="76" r="5" fill="{c}"/><circle cx="226" cy="76" r="5" fill="{c}"/></g>'


DEMO = dict(ocr=d_ocr, spec=d_spec, retail=d_retail, fraud=d_fraud, ops=d_ops)


# The graph --------------------------------------------------------------------
def geometry(m):
    return dict(w=360, xs=[9, 23, 37, 51], tx=72, size=15) if m else dict(w=846, xs=[14, 38, 62, 86], tx=118, size=15.5)


def height(row, m):
    key, lane, merged, title, note, text, link, h = row
    if not m:
        return h
    if key == "live":
        return 236
    room = 288
    if key == "kalpit":
        return 44 + sum(TOP[m][2] * len(wrap(s, TOP[m][1], room)) for s in (note, text)) + 30
    y = 34 + (24 if key in DEMO else 0)
    if note:
        y += 22 * len(wrap(note, 15, room))
    if text:
        y += 22 * len(wrap(text, 15, room))
    return y + (26 if link else 0) + (132 if key in DEMO else 0) + 32


def bend(X, ny, x):
    """Length of the curve that opens a branch, so its pulses arrive in step."""
    q = [(X, ny), (x, ny - 2), (x, ny - 10), (x, 0)]
    pts = [[sum(b * c[j] for b, c in zip(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3), q)) for j in (0, 1)] for u in (k / 40 for k in range(41))]
    return round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])))


def lanes(p, m, i, y0, total):
    """Branch lines, their pulses and the commit of row i."""
    g, t = geometry(m), p.t
    key, lane, merged = ROWS[i][:3]
    h, ny = height(ROWS[i], m), 34 if key != "live" else 38
    base, o = total - y0 - h, ""
    paths = []
    for n, x in enumerate(g["xs"]):
        X = g["xs"][lane]
        if key == "live":
            paths += [(n, f"M{x} {h}V{ny}", 0)] if n == 0 else []
        elif key == "lpu":
            paths.append((n, f"M{X} {ny}V0" if n == 0 else f"M{X} {ny}C{x} {ny - 2} {x} {ny - 10} {x} 0", h - bend(X, ny, x) if n else h - ny))
        elif key == "kalpit" and n:
            paths.append((n, f"M{x} {h}V{ny + 44}C{x} {ny + 12} {X + 22} {ny} {X} {ny}", 0))
        else:
            paths.append((n, f"M{x} {h}V0", 0))
            if n in merged:
                paths.append((n, f"M{x} {h}V{ny + 40}C{x} {ny + 12} {X} {ny + 24} {X} {ny}", 0))
    for n, d, up in paths:
        o += f'<path d="{d}" fill="none" stroke="{t["lane"][n]}" stroke-width="2.5" stroke-opacity="{t["rest"]}"/>'
    for n, d, up in paths:
        s = (base + up + n * 73) % GAP
        k = p.key({0: f"stroke-dashoffset:{s}", 100: f"stroke-dashoffset:{s - GAP}"}, LOOP)
        o += f'<path class="{k}" d="{d}" fill="none" stroke="{t["lane"][n]}" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="{DASH} {GAP - DASH}" stroke-dashoffset="{s}"/>'
    # the commit answers when a pulse goes through it
    x, c = g["xs"][lane], t["lane"][lane]
    at = ((base + h - ny + lane * 73 - DASH) % GAP) / GAP * LOOP
    r = 7.5 if key in DEMO or key == "kalpit" else 6
    k = p.key({0: "transform:scale(1);opacity:.75", 38: "transform:scale(2.5);opacity:0", 100: "transform:scale(2.5);opacity:0"}, LOOP, at - LOOP, "ease-out", (x, ny))
    o += f'<circle class="{k}" cx="{x}" cy="{ny}" r="{r}" fill="{c}" opacity="0"/>'
    if key == "live":
        o += f'<circle cx="{x}" cy="{ny}" r="{r}" fill="{t["bg"]}" stroke="{c}" stroke-width="2.5"/>'
    else:
        k = p.key({0: "transform:scale(1.28)", 30: "transform:scale(1)", 100: "transform:scale(1)"}, LOOP, at - LOOP, "ease-out", (x, ny))
        o += f'<circle cx="{x}" cy="{ny}" r="{r + 3}" fill="{t["bg"]}"/><circle class="{k}" cx="{x}" cy="{ny}" r="{r}" fill="{c}"/>'
        if merged:
            o += f'<circle cx="{x}" cy="{ny}" r="{r - 4.5:g}" fill="{t["bg"]}"/>'
    return o


def rule(p, m, h):
    g = geometry(m)
    return f'<path d="M{g["tx"]} {h - .5}H{g["w"]}" stroke="{p.t["line"]}" stroke-opacity=".7"/>'


def arrow(p, x, y, col, d=0.):
    k = p.key({0: "transform:none", 70: "transform:none", 82: "transform:translateX(5px)", 100: "transform:none"}, 4, -d, "ease-in-out")
    return f'<path class="{k}" d="M{x:.1f} {y}h13m-5 -5l5 5l-5 5" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'


def row(i, m, theme, y0, total):
    key, lane, merged, title, note, text, link, _ = ROWS[i]
    p, g, h = Picture(theme), geometry(m), height(ROWS[i], m)
    t, W, x, z = p.t, g["w"], g["tx"], g["size"]
    o = lanes(p, m, i, y0, total)
    big = key in DEMO or key == "kalpit"
    if i < len(ROWS) - 1:
        o += rule(p, m, h)
    ts, step = 20 if big else 17, 22 if m else 23
    if key == "kalpit":
        ts, z, step = TOP[m]
    o += p.text(x, 44 if key == "kalpit" else 40, title, ts, t["ink"], "6")
    room = W - x if m else (356 if key in DEMO else 700)
    if big:
        cx, cy = (x, 67) if m else (x + width(title, ts, "6") + 12, 39)
        for n in [lane] + merged if key in DEMO else []:
            s, w = p.chip(cx, cy, BRANCH[n], t["lane"][n])
            o += s
            cx += w
        y = 95 if m and key in DEMO else 76 if key == "kalpit" else 70
    else:
        y = 64
    if big or m or note:
        if key == "kalpit" and not m:
            o += p.text(x + width(title, ts, "6") + 14, 44, note, z, t["mute"])
            note = ""
        for s, col in ((note, t["ink"] if big else t["mute"]), (text, t["mute"])):
            for l in wrap(s, z, room) if s else []:
                o += p.text(x, y, l, z, col)
                y += step
        if link:
            o += p.text(x, y + 6, link, z, t["link"], "6") + arrow(p, x + width(link, z, "6") + 7, y + 1, t["link"], i * .5)
            y += 26
    else:  # one-line rows on a wide screen
        o += p.text(x + 230, 40, text, z, t["mute"]) + arrow(p, W - 24, 35, t["link"], i * .5)
    if key in DEMO:
        p.lead = 3.6  # start in the middle of the story, so the first look is never empty
        k = .95 if m else 1
        o += f'<g transform="translate({x if m else W - 302} {y - 4 if m else 18}) scale({k})">{DEMO[key](p)}</g>'
    p.save(name(key, m, theme), W, h, o, ". ".join(s for s in (title, note, text.rstrip("."), link) if s) + ".")


def intro(m, theme):
    """What I do, in large type; the three parts light up in the colours of their branches."""
    p, W = Picture(theme), geometry(m)["w"]
    t, (big, parts, small) = p.t, INTRO
    size, step, z, zs = (30, 37, 18, 27) if m else (38, 47, 21, 31)
    y, o = size, ""
    for l in wrap(big, size, W if m else 640, "6"):
        o += p.text(0, y, l, size, t["ink"], "6")
        y += step
    x, y = 0, y - step + zs + (10 if m else 12)
    for i, s in enumerate(parts):
        w = width(s, z, "6")
        if x and x + w > W:
            x, y = 0, y + zs
        k = p.key({0: "opacity:0", 6: "opacity:1", 30: "opacity:1", 38: "opacity:0", 100: "opacity:0"}, 7.5, i * 2.5 - 8.5, "ease-in-out")
        o += p.text(x, y, s, z, t["mute"], "6") + f'<g class="{k}">' + p.text(x, y, s, z, t["lane"][i + 1], "6") + "</g>"
        x += w + z * .3
    y += zs
    o += p.text(0, y, small, z - 3, t["mute"])
    p.save(name("intro", m, theme), W, y + 26, o, " ".join([big, *parts, small]))


def live(weeks, count, m, theme, y0, total):
    p, g, h = Picture(theme), geometry(m), height(ROWS[0], m)
    t, W, x, z = p.t, g["w"], g["tx"], g["size"]
    what, repo, day = shipped()
    o = lanes(p, m, 0, y0, total) + rule(p, m, h)
    ts, z, step = TOP[m]
    o += p.text(x, 48, "Last shipped", ts, t["ink"], "6")
    date = f"{day.day} {day:%b}"
    o += p.text(W, 48, date, z, t["mute"], "4", "end") if m else p.text(x + width("Last shipped", ts, "6") + 14, 48, date, z, t["mute"])
    lines, y = wrap(f"{repo}: {what}", z, W - x if m else 420), 80
    if len(lines) > 2:
        lines = [lines[0], lines[1].rstrip(",.;:") + " ..."]
    for l in lines:
        o += p.text(x, y, l, z, t["mute"])
        y += step
    # one bar a week, a year long, with a wave running through it
    n, top = len(weeks), max(max(weeks), 1)
    bx, by, bw, bh = (x, 184, W - x, 50) if m else (W - 280, 96, 280, 70)
    step = bw / n
    for j, v in enumerate(weeks):
        a = max(3, bh * (v / top) ** .6)
        k = p.key({0: "transform:none", 12: "transform:scaleY(1.22)", 26: "transform:none", 100: "transform:none"}, 5, j * 2.6 / n - 5, "ease-in-out", (0, by))
        o += f'<rect class="{k}" x="{bx + j * step:.1f}" y="{by - a:.1f}" width="{step * .62:.1f}" height="{a:.1f}" rx="1.2" fill="{t["lane"][0] if v else t["line"]}"/>'
    o += p.text(bx, by + 25, f"{count:,} contributions in the last year", 15, t["mute"])
    p.save(name("live", m, theme), W, h, o, f"Last shipped, {day.day} {day:%b}: {repo}, {what}. {count} contributions in the last year.")


def name(key, m, theme):
    return key + ("-m" if m else "") + ("-light" if theme == "light" else "")


def shipped():
    ups = json.loads((ROOT / "docs/updates.json").read_text(encoding="utf-8"))
    every = [(datetime.fromisoformat(e["date"].replace("Z", "+00:00")), e["title"], k) for k, v in ups.items() for e in v if k in NAMES]
    day, what, k = max(every)
    return what, NAMES[k], day


def contributions(login, token):
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-graph"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    c = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [sum(d["contributionCount"] for d in w["contributionDays"]) for w in c["weeks"]], c["totalContributions"]


def main():
    token = os.environ.get("GITHUB_TOKEN")
    year = contributions("Nickfuse21", token) if token else None
    for m in (False, True):
        hs = [height(r, m) for r in ROWS]
        for theme in THEME:
            intro(m, theme)
            for i in range(1, len(ROWS)):
                row(i, m, theme, sum(hs[:i]), sum(hs))
            if year:
                live(*year, m, theme, 0, sum(hs))


if __name__ == "__main__":
    main()
