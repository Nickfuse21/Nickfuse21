"""The profile page as a commit graph that never stops moving.

Four branches run down the page: career, vision, language and decisions. Every
project is a commit on its branch, one that needs two skills is a merge, and all
of them merge into the job at the top. Each row is its own picture so that it can
carry its own link; the rows line up into one graph, and so do the pulses in it.

    python .github/scripts/graph.py          # standard library only

The top row (last thing shipped, a year of contributions) needs GITHUB_TOKEN and
is left alone without it. Actions runs this every day.

    python .github/scripts/graph.py --pin COMMIT

points the README at the pictures of that commit. Pictures under a fixed address
stay in browser and GitHub caches for minutes; a new address shows at once.
"""
import json
import math
import os
import re
import sys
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
INTRO = ("AI/ML engineer. I build products with AI and run them in production.", [("LLM apps and AI tools,", 2), ("forecasting and decisions,", 3), ("computer vision.", 1)], "Take the train, or click any row to open it.")
BRANCH = ["career", "vision", "language", "decisions"]
GAP, LOOP, DASH = 260, 4.4, 38  # px between trains, seconds to cover that, train length
CARS = "11 2.5 11 2.5 11"

# key, lane, lanes merged in, title, note, text, link words, height on a wide screen
ROWS = [
    ("live", 0, [], "", "", "", "", 150),
    ("kalpit", 0, [1, 2, 3], "Kalpit Ltd", "AI Software Engineer, now", "I build LLM systems and their backend, evaluate them, and keep them running in production.", "", 152),
    ("retail", 3, [1], "Retail Loss Prevention", "", "Ranks store alerts by the money at risk, after checking the camera against the till.", "See the code", 152),
    ("spec", 2, [], "SpecRAG", "", "Answers questions about 5G standards with the exact clause, or says it can't.", "See the code", 152),
    ("fraud", 3, [], "Fraud Decisions", "", "Weighs the chance of fraud against what each action costs, then picks the cheapest safe one.", "See the code", 152),
    ("ops", 3, [], "Ops Manager", "", "Forecasts demand for each product, spots when stock will run short and recommends one move.", "See the code", 152),
    ("ocr", 1, [2], "OCR Pilot", "", "Document AI for Indian and global paperwork, handwriting included, that checks its own fields.", "Open the live app", 152),
    ("sanskrit", 2, [], "SanskritRAG", "", "Finds the passage in Sanskrit texts first, then answers from it and shows the source.", "See the code", 152),
    ("sack", 1, [], "Sack counter", "", "Counts sacks on camera as they pass, and checks the total against the dispatch.", "See the code", 152),
    ("tagger", 1, [3], "Catalog tagger", "", "Tags product photos on its own, and asks a person about the ones it isn't sure of.", "See the code", 152),
    ("ems", 0, [], "Employee Management", "", "Attendance, leave, payroll and tickets in one place, from the first day to the payslip.", "See the code", 152),
    ("check", 2, [1], "How I check a model", "", "I compare its answers with the truth, word by word, then trace each mistake to the step that made it.", "", 338),
    ("run", 0, [], "How a change ships", "", "The path from code to the dashboards I watch.", "", 176),
    ("cost", 0, [], "An AWS bill, about 70% lower", "", "I went through what a business was running and paying for, and cut what it didn't need.", "How it was done", 152),
    ("log", 0, [], "Shipped recently", "", "", "", 262),
    ("infinity", 0, [], "Infinity Assurance", "Software Engineer, AI and ML, Mar to Jul 2026", "", "", 84),
    ("paper", 3, [], "Published research", "", "Co-author of a crop recommendation model that knows when it is unsure. Atlantis Press, 2026.", "Read the paper", 152),
    ("lpu", 0, [1, 2, 3], "Lovely Professional University", "B.Tech in Computer Science, 2022 to 2026", "", "", 78),
]
NAMES = {"OCR-PILOT": "OCR Pilot", "SpecRAG-i": "SpecRAG", "autonomous-retail-loss-prevention-intelligence-platform": "Retail Loss Prevention",
         "autonomous-ai-ops-manager": "Ops Manager", "SanskritRAG": "SanskritRAG", "sack-detection-and-counting-yolov8": "Sack counter",
         "multilabel-image-classification-pytorch": "Catalog tagger", "cost-sensitive-fraud-detection": "Fraud Decisions",
         "EMPLOYEE-MANAGEMENT-SYSTEM-EMS-": "Employee Management", "opspilot": "OpsPilot",
         "CROP-RECCOMENDATION-SYSTEM-USING-AI": "Crop recommendation"}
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


def d_sanskrit(p):
    """A question goes to the shelf; one page comes forward and becomes the answer."""
    t, c, T = p.t, p.t["lane"][2], 6.8
    o = ""
    for i in range(4):
        x, hit = 8 + i * 30, i == 2
        k = p.key({0: "transform:none", 26: "transform:none;animation-timing-function:cubic-bezier(.3,.7,.2,1)", 38: "transform:translateY(-14px)", 92: "transform:translateY(-14px)", 100: "transform:none"}, T) if hit else p.key({0: "opacity:1", 26: "opacity:1", 38: "opacity:.45", 92: "opacity:.45", 100: "opacity:1"}, T)
        lines = "".join(f'<path d="M{x + 9} {42 + j * 10}h{[22, 26, 16, 24, 20][(i + j) % 5]}" stroke="{c if hit and j in (1, 2) else t["mute"]}" stroke-width="{3 if hit and j in (1, 2) else 2}" stroke-linecap="round"/>' for j in range(5))
        o += f'<g class="{k}"><rect x="{x}" y="28" width="44" height="66" rx="3" fill="{t["soft"]}" stroke="{c if hit else t["line"]}"/>{lines}</g>'
    k = p.key({0: "stroke-dashoffset:50", 40: "stroke-dashoffset:50", 50: "stroke-dashoffset:0", 92: "stroke-dashoffset:0", 100: "stroke-dashoffset:-50"}, T)
    o += f'<path class="{k}" d="M150 48h28" stroke="{c}" stroke-width="2" stroke-dasharray="50"/>'
    k = p.key({0: "opacity:0", 48: "opacity:0", 56: "opacity:1", 92: "opacity:1", 100: "opacity:0"}, T)
    return o + f'<g class="{k}">' + p.text(188, 44, "Answer", 14, t["ink"], "6") + p.text(188, 64, "with its verse", 14, t["mute"]) + "</g>"


def d_sack(p):
    """Sacks ride the belt; the count goes up as each one crosses the line."""
    t, c, T, n = p.t, p.t["lane"][1], 8, 5
    o = f'<clipPath id="belt"><path d="M0 0h206v116H0z"/></clipPath><path d="M4 92h202" stroke="{t["mute"]}" stroke-width="2.5"/>'
    k = p.key({0: "stroke-dashoffset:0", 100: "stroke-dashoffset:-248"}, T)
    o += f'<path class="{k}" d="M4 99h202" stroke="{t["line"]}" stroke-width="4" stroke-dasharray="12 19"/><g clip-path="url(#belt)">'
    for i in range(n):
        k = p.key({0: "transform:translateX(-50px)", 100: "transform:translateX(240px)"}, T, -i * T / n)
        b = p.key({0: "opacity:0", 52: "opacity:0", 55: "opacity:1", 82: "opacity:1", 86: "opacity:0", 100: "opacity:0"}, T, -i * T / n)
        o += f'<g class="{k}"><path d="M7 63Q-1 89 7 91H31Q39 89 31 63L23 58 29 49Q19 53 9 49L15 58ZM14 58h10" fill="{t["soft"]}" stroke="{t["mute"]}" stroke-width="1.6" stroke-linejoin="round"/><path class="{b}" d="M-3 54v-9h9M32 45h9v9M41 86v9h-9M6 95h-9v-9" fill="none" stroke="{c}" stroke-width="2.4"/></g>'
    o += f'</g><path d="M121 24v82" stroke="{c}" stroke-width="2" stroke-dasharray="5 4"/>' + p.text(222, 34, "Counted", 14, t["mute"])
    # belt position 101 is the line, reached at (101 + 50) / 290 of the trip
    for i in range(n):
        at = ((i + 1) / n - 1 + 151 / 290) % 1 * T
        k = p.key({0: "opacity:1", 19.9: "opacity:1", 20: "opacity:0", 100: "opacity:0"}, T, at - T)
        o += f'<g class="{k}">' + p.text(222, 80, str(i + 1), 44, t["ink"], "6") + "</g>"
    return o


def d_tagger(p):
    """Tags land one by one; the doubtful one is handed to a person."""
    t, T = p.t, 6.6
    c, ask = p.t["lane"][1], p.t["lane"][3]
    o = f'<rect x="6" y="10" width="96" height="96" rx="6" fill="{t["soft"]}" stroke="{t["line"]}"/><path d="M40 32l-20 12 8 16 8 -4v34h36v-34l8 4 8 -16 -20 -12q-14 10 -28 0z" fill="none" stroke="{t["ink"]}" stroke-width="2.2" stroke-linejoin="round"/>'
    k = p.key({0: "transform:translateX(0);opacity:0", 4: "opacity:1", 22: "transform:translateX(92px);opacity:1", 26: "transform:translateX(92px);opacity:0", 100: "transform:translateX(92px);opacity:0"}, T, 0, "ease-in-out")
    o += f'<path class="{k}" d="M8 12v92" stroke="{c}" stroke-width="2.4"/>'
    for i, (s, col) in enumerate([("shirt", c), ("full sleeve", c), ("linen?", ask)]):
        a = 26 + i * 10
        k = p.key({0: "opacity:0;transform:translateX(-10px)", a: "opacity:0;transform:translateX(-10px);animation-timing-function:cubic-bezier(.2,.7,.2,1)", a + 7: "opacity:1;transform:none", 94: "opacity:1;transform:none", 100: "opacity:0;transform:none"}, T)
        o += f'<g class="{k}">{p.chip(122, 32 + i * 32, s, col)[0]}</g>'
    k = p.key({0: "opacity:0", 58: "opacity:0", 66: "opacity:1", 94: "opacity:1", 100: "opacity:0"}, T)
    return o + f'<g class="{k}"><path d="M184 92h18m-5 -5l5 5l-5 5" fill="none" stroke="{ask}" stroke-width="2"/>' + p.text(212, 97, "Ask a person", 14, t["ink"], "6") + "</g>"


def d_ems(p):
    """A month fills up day by day, leave included, and turns into a payslip."""
    t, c, T = p.t, p.t["lane"][0], 7.2
    o = p.text(6, 14, "Attendance", 13, t["mute"])
    for i in range(28):
        x, y, a = 6 + i % 7 * 19, 24 + i // 7 * 21, 3 + i * 1.6
        col = t["line"] if i % 7 > 4 else t["lane"][3] if i in (9, 10) else c
        k = p.key({0: f"fill:{t['soft']}", a: f"fill:{t['soft']}", a + 3: f"fill:{col}", 94: f"fill:{col}", 100: f"fill:{t['soft']}"}, T)
        o += f'<rect class="{k}" x="{x}" y="{y}" width="15" height="15" rx="3" fill="{t["soft"]}"/>'
    k = p.key({0: "opacity:0;transform:translateY(10px)", 52: "opacity:0;transform:translateY(10px);animation-timing-function:cubic-bezier(.2,.7,.2,1)", 62: "opacity:1;transform:none", 94: "opacity:1;transform:none", 100: "opacity:0;transform:none"}, T)
    v = p.key({0: "stroke-dashoffset:24", 66: "stroke-dashoffset:24", 74: "stroke-dashoffset:0", 100: "stroke-dashoffset:0"}, T)
    o += f'<g class="{k}"><rect x="178" y="14" width="112" height="92" rx="5" fill="{t["bg"]}" stroke="{t["line"]}"/>' + p.text(190, 36, "Payslip", 14, t["ink"], "6")
    o += f'<path d="M190 52h58M190 66h44" stroke="{t["mute"]}" stroke-width="3" stroke-linecap="round"/><path d="M190 88h36" stroke="{c}" stroke-width="5" stroke-linecap="round"/><path class="{v}" d="M258 86l6 6 12 -13" fill="none" stroke="{c}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="24"/></g>'
    return o


def d_cost(p):
    """The bill before, and what is left of it."""
    t, c, T = p.t, p.t["lane"][0], 6
    o = p.text(6, 26, "Before", 14, t["mute"]) + f'<rect x="6" y="36" width="284" height="16" rx="3" fill="{t["mute"]}" opacity=".55"/>' + p.text(6, 80, "After", 14, t["ink"], "6")
    k = p.key({0: "transform:scaleX(3.333)", 14: "transform:scaleX(3.333);animation-timing-function:cubic-bezier(.6,0,.2,1)", 46: "transform:none", 92: "transform:none", 100: "transform:scaleX(3.333)"}, T, origin=(6, 98))
    o += f'<rect x="6.5" y="90.5" width="283" height="15" rx="3" fill="none" stroke="{t["line"]}" stroke-dasharray="4 4"/><rect class="{k}" x="6" y="90" width="85" height="16" fill="{c}"/>'
    k = p.key({0: "opacity:0", 44: "opacity:0", 52: "opacity:1", 92: "opacity:1", 97: "opacity:0", 100: "opacity:0"}, T)
    return o + f'<g class="{k}">' + p.text(290, 80, "about 70% gone", 14, c, "6", "end") + "</g>"


def d_paper(p):
    """The same model twice: a narrow curve when it is sure, a wide one when it is not."""
    t, c, T = p.t, p.t["lane"][3], 7
    bell = "M20 92C96 92 112 12 148 12S200 92 276 92z"
    o = f'<path d="M6 92h284" stroke="{t["line"]}" stroke-width="2"/>'
    k = p.key({0: "transform:scale(.42,1)", 34: "transform:scale(.42,1)", 50: "transform:scale(1,.42)", 84: "transform:scale(1,.42)", 100: "transform:scale(.42,1)"}, T, 0, "cubic-bezier(.6,0,.3,1)", (148, 92))
    f = p.key({0: f"fill:{t['lane'][0]}", 34: f"fill:{t['lane'][0]}", 50: f"fill:{c}", 84: f"fill:{c}", 100: f"fill:{t['lane'][0]}"}, T)
    o += f'<g class="{k}"><path class="{f}" d="{bell}" fill="{c}" opacity=".45"/></g><path d="M148 92v8" stroke="{t["mute"]}" stroke-width="2"/>'
    k = p.key({0: "opacity:1", 32: "opacity:1", 38: "opacity:0", 94: "opacity:0", 100: "opacity:1"}, T)
    o += f'<g class="{k}">' + p.text(198, 40, "Sure:", 14, t["ink"], "6") + p.text(198, 59, "recommend", 14, t["mute"]) + "</g>"
    k = p.key({0: "opacity:0", 46: "opacity:0", 52: "opacity:1", 82: "opacity:1", 88: "opacity:0", 100: "opacity:0"}, T)
    return o + f'<g class="{k}">' + p.text(198, 22, "Unsure:", 14, t["ink"], "6") + p.text(198, 41, "say so", 14, t["mute"]) + "</g>"


DEMO = dict(ocr=d_ocr, spec=d_spec, retail=d_retail, fraud=d_fraud, ops=d_ops, sanskrit=d_sanskrit, sack=d_sack, tagger=d_tagger, ems=d_ems, cost=d_cost, paper=d_paper)


# Rows with a picture as wide as the column -------------------------------------
def w_check(p, W, m):
    """A diff of the truth against the answer, the error rate, and the step at fault."""
    t, T, z = p.t, 8, 16 if m else 19
    good, bad = t["lane"][0], t["bad"]
    truth = [("Refunds close in ", 0), ("14", 1), (" days with ", 0), ("a", 1), (" receipt", 0)]
    read = [("Refunds close in ", 0), ("40", 1), (" days with receipt", 0)]
    o = f'<rect x=".5" y=".5" width="{W - 1}" height="{112 if m else 118}" rx="6" fill="none" stroke="{t["line"]}"/><path d="M.5 32V6.5a6 6 0 0 1 6 -6H{W - 6.5}a6 6 0 0 1 6 6V32z" fill="{t["soft"]}" stroke="{t["line"]}"/>'
    o += p.text(14, 21, "Truth and answer, an example", 13, t["mute"])
    for j, (parts, sign, col) in enumerate([(truth, "+", good), (read, "-", bad)]):
        y = 40 + j * 36
        line = f'<rect x="1" y="{y}" width="{W - 2}" height="34" fill="{col}" opacity="{p.t["tint"]}"/>' + p.text(14, y + 23, sign, z, col, "6")
        x, a = 36, 34 + j * 6
        for s, wrong in parts:
            w = width(s, z)
            if wrong:
                k = p.key({0: "opacity:0", a: "opacity:0", a + 5: "opacity:.5", 95: "opacity:.5", 100: "opacity:0"}, T)
                line += f'<rect class="{k}" x="{x - 1:.1f}" y="{y + 6}" width="{w + 2:.1f}" height="23" rx="3" fill="{col}"/>'
            line += p.text(x, y + 23, s, z, t["ink"])
            x += w
        if j:  # the answer is written out as a model would
            k = p.key({0: "transform:scaleX(0)", 4: "transform:scaleX(0)", 28: "transform:none", 95: "transform:none", 100: "transform:scaleX(0)"}, T, 0, "linear", (0, 0))
            o += f'<clipPath id="read"><rect class="{k}" width="{W}" height="130"/></clipPath><g clip-path="url(#read)">{line}</g>'
        else:
            o += line
    n = len("".join(s for s, _ in truth).split())
    facts = [("1 left out", bad), ("1 swapped", bad), (f"2 of {n} words wrong, a {200 / n:.0f}% word error rate", t["ink"])]
    x, y = 0, 142
    for i, (s, col) in enumerate(facts):
        a = 44 + i * 5
        k = p.key({0: "opacity:0", a: "opacity:0", a + 5: "opacity:1", 95: "opacity:1", 100: "opacity:0"}, T)
        if m and i == 2:
            x, y = 0, 166
        o += f'<g class="{k}">' + p.text(x, y, s, 14 if m else 15, col, "6") + "</g>"
        x += width(s, 15, "6") + 22
    # the pipeline, with the step that made the mistake
    y, steps = (200 if m else 182), ["Data", "Retrieval", "Model", "Output"]
    gap = W / 4
    o += f'<path d="M{gap / 2:.0f} {y}H{W - gap / 2:.0f}" stroke="{t["line"]}" stroke-width="2"/>'
    k = p.key({0: "opacity:0;transform:none", 62: "opacity:0;transform:none", 64: f"opacity:1;transform:none;animation-timing-function:cubic-bezier(.5,0,.2,1)", 76: f"opacity:1;transform:translateX({-gap:.0f}px)", 95: f"opacity:1;transform:translateX({-gap:.0f}px)", 100: f"opacity:0;transform:translateX({-gap:.0f}px)"}, T)
    for i, s in enumerate(steps):
        x = gap * (i + .5)
        o += f'<circle cx="{x:.0f}" cy="{y}" r="7" fill="{t["bg"]}" stroke="{t["mute"]}" stroke-width="2.4"/>' + p.text(x, y + 28, s, 14, t["mute"], "4", "middle")
    x = gap * 3.5
    return o + f'<g class="{k}"><circle cx="{x:.0f}" cy="{y}" r="13" fill="{bad}" opacity=".25"/><circle cx="{x:.0f}" cy="{y}" r="7" fill="{bad}"/></g>'


def w_run(p, W, m):
    """A workflow run: each job spins, passes and hands over to the next."""
    t, c, T = p.t, p.t["lane"][0], 9
    jobs = [("Build", "Python, LLMs, MCP"), ("Test", "Unit and API"), ("Evaluate", "LLM evals, WER"), ("Deploy", "AWS, Cloudflare"), ("Watch", "Grafana, PostHog")]
    o, n = "", len(jobs)
    bw, bh, gap = (W, 46, 14) if m else ((W - 4 * 18) / 5, 74, 18)
    for i, (s, sub) in enumerate(jobs):
        x, y = (0, i * (bh + gap)) if m else (i * (bw + gap), 0)
        a = 4 + i * 15
        if i:
            d = f"M20 {y - gap}v{gap}" if m else f"M{x - gap:.1f} {y + bh / 2}h{gap}"
            k = p.key({0: "stroke-dashoffset:20", a - 3: "stroke-dashoffset:20", a: "stroke-dashoffset:0", 95: "stroke-dashoffset:0", 100: "stroke-dashoffset:20"}, T)
            o += f'<path d="{d}" stroke="{t["line"]}" stroke-width="2.4"/><path class="{k}" d="{d}" stroke="{c}" stroke-width="2.4" stroke-dasharray="20"/>'
        k = p.key({0: f"stroke:{t['line']}", a: f"stroke:{t['line']}", a + 1: f"stroke:{t['lane'][3]}", a + 11: f"stroke:{t['lane'][3]}", a + 13: f"stroke:{c}", 95: f"stroke:{c}", 100: f"stroke:{t['line']}"}, T)
        o += f'<rect class="{k}" x="{x + 1:.1f}" y="{y + 1}" width="{bw - 2:.1f}" height="{bh - 2}" rx="6" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.6"/>'
        cx, cy = x + 20, y + (23 if m else 25)
        o += f'<circle cx="{cx:.1f}" cy="{cy}" r="8" fill="none" stroke="{t["line"]}" stroke-width="2.4"/>'
        spin = p.key({0: "transform:rotate(0)", 100: "transform:rotate(360deg)"}, .9, 0, "linear", (cx, cy))
        k = p.key({0: "opacity:0", a: "opacity:0", a + .5: "opacity:1", a + 11.5: "opacity:1", a + 12: "opacity:0", 100: "opacity:0"}, T)
        o += f'<g class="{k}"><path class="{spin}" d="M{cx:.1f} {cy - 8}a8 8 0 0 1 8 8" fill="none" stroke="{t["lane"][3]}" stroke-width="2.6" stroke-linecap="round"/></g>'
        k = p.key({0: "opacity:0;transform:scale(.4)", a + 11.5: "opacity:0;transform:scale(.4);animation-timing-function:cubic-bezier(.2,.8,.2,1)", a + 14: "opacity:1;transform:none", 95: "opacity:1;transform:none", 100: "opacity:0;transform:none"}, T, origin=(cx, cy))
        o += f'<g class="{k}"><circle cx="{cx:.1f}" cy="{cy}" r="9.5" fill="{c}"/><path d="M{cx - 4:.1f} {cy}l3 3.4 5.6 -6.4" fill="none" stroke="{t["bg"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
        o += p.text(cx + 18, cy + 5.5, s, 16, t["ink"], "6")
        o += p.text(W - 14, cy + 5, sub, 13.5, t["mute"], "4", "end") if m else p.text(x + 12, y + 57, sub, 12.4, t["mute"])
    return o


def w_log(p, W, m):
    """The latest update of each project, read out one after another."""
    t, T = p.t, 10
    o, rows = "", newest()[:5]
    step, z = (47, 14.5) if m else (38, 15.5)
    for i, (day, what, repo) in enumerate(rows):
        y, a = i * step, i * 18
        k = p.key({0: "opacity:0", a: "opacity:0", a + 3: "opacity:1", a + 16: "opacity:1", a + 20: "opacity:0", 100: "opacity:0"} if a + 20 < 100 else {0: "opacity:0", a: "opacity:0", a + 3: "opacity:1", 97: "opacity:1", 100: "opacity:0"}, T)
        o += f'<rect class="{k}" x="-10" y="{y}" width="{W + 10}" height="{step - 4}" rx="6" fill="{t["soft"]}" opacity="0"/>'
        date = f"{day.day} {day:%b}"
        b, x = (y + 18, 0) if m else (y + 23, 0)
        o += p.text(x, b, repo, z, t["ink"], "6") + p.text(W - 8, b, date, z - 1.5, t["mute"], "4", "end")
        room = W - 8 if m else W - 290
        cut = wrap(what, z, room)
        s = cut[0] if len(cut) == 1 else wrap(what, z, room - 18)[0].rstrip(",.;:") + "..."
        o += p.text(0, b + 20, s, z - .5, t["mute"]) if m else p.text(205, b, s, z, t["mute"])
    return o


# painter, height on a phone, seconds already played at first sight; on a wide screen the row height in ROWS decides
WIDE = dict(check=(w_check, 232, 4.6), run=(w_run, 290, 4.2), log=(w_log, 236, 0))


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
    if key in WIDE:
        return (22 * len(wrap(text, 15, room)) if text else 0) + 64 + WIDE[key][1] + 26
    y = 34 + (24 if chips(row) else 0)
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
        o += f'<path class="{k}" d="{d}" fill="none" stroke="{t["lane"][n]}" stroke-width="6" stroke-dasharray="{CARS} {GAP - DASH}" stroke-dashoffset="{s}"/>'
    # the commit answers when a pulse goes through it
    x, c = g["xs"][lane], t["lane"][lane]
    at = ((base + h - ny + lane * 73 - DASH) % GAP) / GAP * LOOP
    r = 7.5 if key in DEMO or key in WIDE or key == "kalpit" else 6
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


def chips(row):
    """Labels name the skills; the career branch needs none."""
    return [n for n in [row[1]] + row[2] if n] if row[0] in DEMO else []


def row(i, m, theme, y0, total):
    key, lane, merged, title, note, text, link, _ = ROWS[i]
    p, g, h = Picture(theme), geometry(m), height(ROWS[i], m)
    t, W, x, z = p.t, g["w"], g["tx"], g["size"]
    o = lanes(p, m, i, y0, total)
    big = key in DEMO or key in WIDE or key == "kalpit"
    if i < len(ROWS) - 1:
        o += rule(p, m, h)
    ts, step = 20 if big else 17, 22 if m else 23
    if key == "kalpit":
        ts, z, step = TOP[m]
    o += p.text(x, 44 if key == "kalpit" else 40, title, ts, t["ink"], "6")
    room = W - x if m else (356 if key in DEMO else 700)
    if big:
        cx, cy = (x, 67) if m else (x + width(title, ts, "6") + 12, 39)
        for n in chips(ROWS[i]):
            s, w = p.chip(cx, cy, BRANCH[n], t["lane"][n])
            o += s
            cx += w
        y = 95 if m and chips(ROWS[i]) else 76 if key == "kalpit" else 68 if m else 70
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
    if key in WIDE:
        p.lead = WIDE[key][2]
        o += f'<g transform="translate({x} {y - 6 if text else 58})">{WIDE[key][0](p, W - x, m)}</g>'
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
    for l in wrap(big, size, W if m else 740, "6"):
        o += p.text(0, y, l, size, t["ink"], "6")
        y += step
    x, y = 0, y - step + zs + (10 if m else 12)
    for i, (s, lane) in enumerate(parts):
        w = width(s, z, "6")
        if x and x + w > W:
            x, y = 0, y + zs
        k = p.key({0: "opacity:0", 6: "opacity:1", 30: "opacity:1", 38: "opacity:0", 100: "opacity:0"}, 7.5, i * 2.5 - 8.5, "ease-in-out")
        o += p.text(x, y, s, z, t["mute"], "6") + f'<g class="{k}">' + p.text(x, y, s, z, t["lane"][lane], "6") + "</g>"
        x += w + z * .3
    y += zs
    o += p.text(0, y, small, z - 3, t["mute"])
    p.save(name("intro", m, theme), W, y + 26, o, " ".join([big, *(s for s, _ in parts), small]))


# The ride ---------------------------------------------------------------------
# station, colour of its line, what the board announces
STATIONS = [
    ("Lovely Professional University", 0, "B.Tech in Computer Science. Change here for Industry."),
    ("Infinity Assurance", 0, "Software Engineer, AI and ML. Change here for Kalpit."),
    ("Sack Counter", 1, "Please stand clear. Every sack is being counted."),
    ("Fraud Decisions", 3, "Please mind the gap between risk and cost."),
    ("SpecRAG", 2, "Please keep your clause number ready."),
    ("OCR Pilot", 1, "Doors open to the live app. Change for Language."),
    ("Retail Loss Prevention", 3, "Next to the till, please. Change here for Vision."),
    ("Kalpit Ltd", 0, "AI Software Engineer. Change here for all lines."),
]


def ride(m, theme):
    """The camera travels with a train; stations slide in, stop, open the doors and leave."""
    p, W = Picture(theme), geometry(m)["w"]
    t, n = p.t, len(STATIONS)
    T, seg, stay = n * 5.6, 100 / n, .46  # a station lasts 5.6 s, 46% of it standing
    D, led = 1000, "#ffb82e"
    bh = 104 if m else 84  # the board
    cx, nose, rail = (150, 306, bh + 176) if m else (360, 716, bh + 182)
    H, top = rail + 24, rail - 92
    go = "animation-timing-function:cubic-bezier(.5,0,.25,1)"

    def travel(px, unit="px", what="translateX", sign=-1):
        """Move by px between stations and stand still at each."""
        fr = {}
        for i in range(n):
            fr[round(i * seg, 3)] = f"transform:{what}({sign * i * px:g}{unit})"
            fr[round((i + stay) * seg, 3)] = f"transform:{what}({sign * i * px:g}{unit});{go}"
        fr[100] = f"transform:{what}({sign * n * px:g}{unit})"
        return fr

    p.lead = (n - 2) * 5.6 - 2  # first sight: on the way into Retail Loss Prevention
    o = f'<clipPath id="all"><rect width="{W}" height="{H}" rx="6"/></clipPath><g clip-path="url(#all)">'
    # the city, far away and slow; its pattern repeats every 400 px
    city = "".join(f'<path d="M{x} {rail}v-{h}h{w}v{h}z" fill="{t["soft"]}"/>' + "".join(f'<path d="M{x + 7 + a * 12} {rail - h + 12 + b * 14}h4" stroke="{t["line"]}" stroke-width="5"/>' for a in range((w - 8) // 12) for b in range(3) if (x + a * 3 + b * 5) % 4)
                   for x, w, h in [(0, 44, 96), (52, 30, 132), (96, 58, 78), (166, 34, 118), (214, 50, 98), (276, 26, 146), (312, 64, 86)])
    k = p.key(travel(200), T)
    o += f'<g class="{k}"><defs><g id="city">{city}</g></defs>' + "".join(f'<use href="#city" x="{x * 400}"/>' for x in range(200 * n // 400 + W // 400 + 2)) + "</g>"
    # viaduct, poles and stations pass at full speed
    k, near = p.key(travel(D), T), ""
    for i in range(n + 1):
        name_, lane, _ = STATIONS[i % n]
        c, x = t["lane"][lane], i * D + cx
        size = min(20, (W - 80) / width(name_, 1, "6"))
        w = width(name_, size, "6") + 46
        near += "".join(f'<path d="M{x + q} {rail}V{bh + 14}" stroke="{t["line"]}" stroke-width="6"/>' for q in ((-190, 190) if m else (-300, 0, 300)))
        near += f'<path d="M{x - 420} {bh + 12}H{x + 420}" stroke="{t["line"]}" stroke-width="5" stroke-linecap="round"/><rect x="{x - 420}" y="{rail - 6}" width="840" height="10" fill="{t["line"]}"/>'
        near += f'<rect x="{x - w / 2:.1f}" y="{bh + 26}" width="{w:.1f}" height="36" rx="5" fill="{t["bg"]}" stroke="{c}" stroke-width="2"/><circle cx="{x - w / 2 + 19:.1f}" cy="{bh + 44}" r="6" fill="none" stroke="{c}" stroke-width="4"/>' + p.text(x - w / 2 + 34, bh + 44 + size * .36, name_, size, t["ink"], "6")
        near += "".join(f'<path d="M{x + 500 + q} {rail}V{bh + 40}h-26" fill="none" stroke="{t["line"]}" stroke-width="3"/>' for q in (-40, 40))
    o += f'<g class="{k}">{near}</g>'
    o += f'<path d="M0 {rail + 6}H{W}" stroke="{t["mute"]}" stroke-width="3"/>'
    k = p.key(travel(D), T)
    o += f'<g class="{k}"><path d="M0 {rail + 14}H{n * D + W}" stroke="{t["line"]}" stroke-width="7" stroke-dasharray="14 11"/></g>'
    # the train
    stripe = {}
    for i, (_, lane, _) in enumerate(STATIONS):
        stripe[round(i * seg, 3)] = stripe[round((i + stay) * seg, 3)] = f"stroke:{t['lane'][lane]}"
    stripe[100] = stripe[0]
    line = p.key(stripe, T)
    body, glass = ("#c9d1d9", "#1b2330") if theme == "dark" else ("#f6f8fa", "#33404f")
    edge, warm = "#8b949e", "#ffe2a0"
    bob = p.key({0: "transform:none", 50: "transform:translateY(.8px)", 100: "transform:none"}, .5, 0, "ease-in-out")
    o += f'<g class="{bob}"><path d="M{nose - 6} {rail - 28}L{W + 60} {rail - 46}V{rail + 6}z" fill="{warm}" opacity=".16"/>'
    o += f'<path d="M-10 {top}H{nose - 62}Q{nose - 22} {top + 2} {nose - 8} {top + 46}Q{nose} {rail - 22} {nose - 4} {rail - 8}H-10z" fill="{body}" stroke="{edge}" stroke-width="1.5"/>'
    o += f'<path d="M{nose - 58} {top + 14}Q{nose - 34} {top + 16} {nose - 22} {top + 46}H{nose - 58}z" fill="{glass}"/><path d="M{nose - 18} {rail - 26}h12" stroke="{warm}" stroke-width="6" stroke-linecap="round"/>'
    o += f'<path class="{line}" d="M-10 {rail - 22}H{nose - 24}" stroke="{t["lane"][1]}" stroke-width="7"/><path d="M-10 {rail - 8}H{nose - 4}" stroke="{edge}" stroke-width="4"/>'
    left, right = {0: "transform:none"}, {0: "transform:none"}
    for i in range(n):
        for d, sg in ((left, "-"), (right, "")):
            d[round((i + .03) * seg, 3)] = "transform:none;animation-timing-function:ease-in-out"
            d[round((i + .1) * seg, 3)] = d[round((i + .33) * seg, 3)] = f"transform:translateX({sg}14px);animation-timing-function:ease-in-out"
            d[round((i + .41) * seg, 3)] = "transform:none"
    left[100] = right[100] = "transform:none"
    kl, kr = p.key(left, T), p.key(right, T)
    doors = [cx - 96, cx + 40] if m else [cx - 262, cx - 72, cx + 118]
    for j, x in enumerate(doors):
        y, dh = top + 12, 72
        o += f'<clipPath id="d{j}"><path d="M{x - 17} {y}h34v{dh}h-34z"/></clipPath><path d="M{x - 17} {y}h34v{dh}h-34z" fill="{warm}"/>'
        o += f'<circle cx="{x}" cy="{y + 27}" r="5.5" fill="{glass}"/><path d="M{x - 9} {y + dh}V{y + 45}q0 -9 9 -9t9 9V{y + dh}z" fill="{glass}"/><g clip-path="url(#d{j})">'
        for kk, q in ((kl, -17), (kr, 0)):
            o += f'<g class="{kk}"><rect x="{x + q}" y="{y}" width="17" height="{dh}" fill="{body}" stroke="{edge}"/><rect x="{x + q + 4}" y="{y + 9}" width="9" height="28" rx="2" fill="{glass}"/></g>'
        o += "</g>"
    for a, b in zip([-40] + doors, doors + [nose - 58]):
        x0, x1 = a + 28, b - (28 if b in doors else 14)
        cnt = max(1, round((x1 - x0) / 62))
        ww = (x1 - x0 - (cnt - 1) * 8) / cnt
        for q in range(cnt):
            x = x0 + q * (ww + 8)
            if x + ww < 0 or ww < 16:
                continue
            o += f'<rect x="{x:.1f}" y="{top + 18}" width="{ww:.1f}" height="32" rx="4" fill="{glass}"/>'
            if (q + int(a)) % 3 and ww > 30:  # someone is on board
                h = x + ww * (.38 + .2 * (q % 2))
                o += f'<circle cx="{h:.1f}" cy="{top + 33}" r="5" fill="{warm}" opacity=".75"/><path d="M{h - 9:.1f} {top + 50}q0 -10 9 -10t9 10z" fill="{warm}" opacity=".75"/>'
    roll = travel(520, "deg", "rotate", 1)
    for x in ([20, 60, nose - 84, nose - 44] if m else [40, 84, 300, 344, nose - 110, nose - 66]):
        k = p.key(roll, T, origin=(x, rail - 2))
        o += f'<circle cx="{x}" cy="{rail - 2}" r="9" fill="{glass}" stroke="{edge}" stroke-width="2"/><path class="{k}" d="M{x - 7} {rail - 2}h14" stroke="{edge}" stroke-width="2"/>'
    o += "</g></g>"
    # the board
    o += f'<rect width="{W}" height="{bh}" rx="6" fill="#0a0d12"/><rect x=".5" y=".5" width="{W - 1}" height="{bh - 1}" rx="5.5" fill="none" stroke="{t["line"]}"/>'
    pad, tx = (14, 14) if m else (20, 74)
    here, there = {}, {}
    for i in range(n):
        for d, on, off in ((here, 1, 0), (there, 0, 1)):
            d[round(i * seg, 3)] = d[round((i + stay) * seg - .02, 3)] = f"opacity:{on}"
            d[round((i + stay) * seg, 3)] = d[round((i + 1) * seg - .02, 3)] = f"opacity:{off}"
    here[100], there[100] = "opacity:1", "opacity:0"
    if not m:  # the loudspeaker speaks while the train stands
        o += f'<path d="M22 36h8l11 -9v30l-11 -9h-8z" fill="{led}"/>'
        o += f'<g class="{p.key(here, T)}">' + "".join(f'<path class="{p.key({0: "opacity:.2", 40: "opacity:1", 100: "opacity:.2"}, 1.1, q * .22, "ease-in-out")}" d="M{47 + q * 6} {35 - q * 4}q{5 + q * 2} {7 + q * 4} 0 {14 + q * 8}" fill="none" stroke="{led}" stroke-width="2.6" stroke-linecap="round"/>' for q in (0, 1)) + "</g>"
    for d, s in ((here, "Now at"), (there, "Next station")):
        o += f'<g class="{p.key(d, T)}">' + p.text(tx, 22 if m else 20, s, 13, "#9198a1", "6") + "</g>"
    mw = 0 if m else 212
    for i, (s, lane, say) in enumerate(STATIONS):
        a, b = ((i - 1 + stay) % n) * seg, (i + stay) * seg
        up, on, out = "opacity:0;transform:translateY(9px)", "opacity:1;transform:none", "opacity:0;transform:translateY(-9px)"
        if a < b:
            fr = {0: up, a: up, a + .5: on, b - .5: on, b: out, 100: out}
        else:  # the first station is announced across the end of the loop
            fr = {0: on, b - .5: on, b: out, a - .01: up, a: up, a + .5: on, 100: on}
        room = W - tx - pad - mw
        z = min(26 if m else 34, room / width(s, 1, "led"))
        k = p.key({round(q, 3): v for q, v in fr.items()}, T)
        o += f'<g class="{k}">' + p.text(tx, 47 if m else 50, s, z, led, "led")
        zz = 14.5 if m else min(18.5, room / width(say, 1, "led"))
        for j, l in enumerate(wrap(say, zz, room, "led") if m else [say]):
            o += p.text(tx, (69 if m else 73) + j * 18, l, zz, led, "led")
        o += "</g>"
    if not m:  # the line map: where the train is on the route
        x0, x1, y = W - mw + 16, W - 24, 46
        step = (x1 - x0) / (n - 1)
        o += "".join(f'<path d="M{x0 + step * i:.1f} {y}h{step:.1f}" stroke="{t["lane"][STATIONS[i + 1][1]] if theme == "dark" else THEME["dark"]["lane"][STATIONS[i + 1][1]]}" stroke-width="4"/>' for i in range(n - 1))
        o += "".join(f'<circle cx="{x0 + step * i:.1f}" cy="{y}" r="5" fill="#0a0d12" stroke="#c9d1d9" stroke-width="2.4"/>' for i in range(n))
        fr = travel(step, sign=1)
        fr[round((n - 1 + stay) * seg, 3)] += ";opacity:1"
        fr[round((n - 1 + stay) * seg + 1, 3)] = f"transform:translateX({(n - 1) * step:g}px);opacity:0"
        fr[99] = "transform:none;opacity:0"
        fr[100] = "transform:none;opacity:1"
        blink = p.key({0: "opacity:1", 50: "opacity:.35", 100: "opacity:1"}, 1.2, 0, "ease-in-out")
        o += f'<g class="{p.key(fr, T)}"><circle class="{blink}" cx="{x0}" cy="{y}" r="9" fill="{led}"/></g>'
        o += p.text(x0 - 5, 22, "Line map", 12, "#9198a1", "6")
    names = ", ".join(s for s, _, _ in STATIONS)
    p.save(name("ride", m, theme), W, H + 22, o + f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="none" stroke="{t["line"]}"/>', f"A metro ride through my work. Stations: {names}.")


def live(weeks, count, m, theme, y0, total):
    p, g, h = Picture(theme), geometry(m), height(ROWS[0], m)
    t, W, x, z = p.t, g["w"], g["tx"], g["size"]
    last = newest()[:3]
    day, names = last[0][0], sorted((u[2] for u in last), key=lambda n: (n == "OCR Pilot", n))
    what = "New work on " + ", ".join(names[:-1]) + " and " + names[-1]
    o = lanes(p, m, 0, y0, total) + rule(p, m, h)
    ts, z, step = TOP[m]
    o += p.text(x, 48, "Last shipped", ts, t["ink"], "6")
    date = f"{day.day} {day:%b}"
    o += p.text(W, 48, date, z, t["mute"], "4", "end") if m else p.text(x + width("Last shipped", ts, "6") + 14, 48, date, z, t["mute"])
    lines, y = wrap(what, z, W - x if m else 420), 80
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
    p.save(name("live", m, theme), W, h, o, f"Last shipped, {day.day} {day:%b}. {what}. {count} contributions in the last year.")


def name(key, m, theme):
    return key + ("-m" if m else "") + ("-light" if theme == "light" else "")


def every():
    """All updates in docs/updates.json, newest first."""
    ups = json.loads((ROOT / "docs/updates.json").read_text(encoding="utf-8"))
    return sorted(((datetime.fromisoformat(e["date"].replace("Z", "+00:00")), e["title"], NAMES[k]) for k, v in ups.items() for e in v if k in NAMES), reverse=True)


def newest():
    """The latest update of each project, newest first."""
    seen = {}
    for u in every():
        seen.setdefault(u[2], u)
    return list(seen.values())


def contributions(login, token):
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-graph"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    c = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [sum(d["contributionCount"] for d in w["contributionDays"]) for w in c["weeks"]], c["totalContributions"]


def pin(commit):
    page = ROOT / "README.md"
    text = page.read_text(encoding="utf-8")
    base = f"https://raw.githubusercontent.com/Nickfuse21/Nickfuse21/{commit}/assets/graph/"
    page.write_text(re.sub(r'(?<=")(?:https://raw\.githubusercontent\.com/Nickfuse21/Nickfuse21/\w+/)?assets/graph/', base, text), encoding="utf-8")


def main():
    if sys.argv[1:2] == ["--pin"]:
        return pin(sys.argv[2])
    token = os.environ.get("GITHUB_TOKEN")
    year = contributions("Nickfuse21", token) if token else None
    for m in (False, True):
        hs = [height(r, m) for r in ROWS]
        for theme in THEME:
            intro(m, theme)
            ride(m, theme)
            for i in range(1, len(ROWS)):
                row(i, m, theme, sum(hs[:i]), sum(hs))
            if year:
                live(*year, m, theme, 0, sum(hs))


if __name__ == "__main__":
    main()
