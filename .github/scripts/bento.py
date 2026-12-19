"""Bento tiles for the profile README. Run: python3 .github/scripts/bento.py"""
import base64
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets"
SERIF = "Georgia, 'Iowan Old Style', 'Noto Serif', 'Times New Roman', serif"
SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Roboto, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
INK, TILE, LINE, MU, FG, AC, PAPER, OK = "#0E0F12", "#16181D", "#2A2E37", "#9AA0AB", "#F1EFEA", "#FF5B33", "#F3EEE4", "#5FD39A"

ANIM = """
.u{opacity:0;animation:u .9s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes u{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
.bl{animation:bl 1.4s ease-in-out infinite}@keyframes bl{50%{opacity:.25}}
.ping{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}
@keyframes ping{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.2);opacity:0}}
.fl{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-8px)}}
.grow{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow 1.4s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes grow{to{transform:scaleX(1)}}
.draw{stroke-dasharray:1200;stroke-dashoffset:1200;animation:draw 2s .9s ease-out forwards}@keyframes draw{to{stroke-dashoffset:0}}
.spin{transform-box:view-box;animation:spin 14s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
.scan{animation:scan 3.4s ease-in-out infinite}@keyframes scan{0%{transform:translateY(0);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translateY(230px);opacity:0}}
.tw{animation:tw 3.4s steps(1) infinite}@keyframes tw{0%,30%{opacity:0}31%,100%{opacity:1}}
"""


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{ANIM}</style>{body}</svg>')


def chip(x, y, text, fill=None, fg=FG, stroke=LINE, size=22):
    w = int(len(text) * size * 0.56 + 36)
    f = fill or "none"
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{size + 22}" rx="{(size + 22) / 2}" fill="{f}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + 18}" y="{y + size + 4}" font-family="{SANS}" font-size="{size}" fill="{fg}">{text}</text>'), w


def row_a():
    me = base64.b64encode((OUT / "me.jpg").read_bytes()).decode()
    chips, x = [], 56
    for t in ["Machine Learning Engineer", "Agentic AI", "FastAPI"]:
        c, w = chip(x, 470, t)
        chips.append(c)
        x += w + 12
    body = f'''
  <defs><clipPath id="ph"><rect x="812" y="0" width="388" height="360" rx="28"/></clipPath>
  <linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></linearGradient></defs>
  <rect width="792" height="560" rx="28" fill="{TILE}"/>
  <text class="u" x="56" y="92" font-family="{SANS}" font-size="26" fill="{MU}">Hi, I'm Nikhil Pratap Singh</text>
  <g font-family="{SERIF}" font-size="74" fill="{FG}" letter-spacing="-1.5">
    <text class="u" style="animation-delay:.15s" x="52" y="200">I build AI systems</text>
    <text class="u" style="animation-delay:.3s" x="52" y="286">that businesses can</text>
    <text class="u" style="animation-delay:.45s" x="52" y="372">actually <tspan fill="{AC}" font-style="italic">trust.</tspan></text>
  </g>
  <path class="draw" d="M330 392 C 380 384, 440 388, 496 380" fill="none" stroke="{AC}" stroke-width="3.5" stroke-linecap="round"/>
  <g class="u" style="animation-delay:.7s">{''.join(chips)}</g>

  <g clip-path="url(#ph)">
    <image x="812" y="-20" width="388" height="400" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{me}" xlink:href="data:image/jpeg;base64,{me}"/>
    <rect x="812" y="0" width="388" height="360" fill="url(#sh)"/>
  </g>
  <rect x="836" y="298" width="214" height="40" rx="20" fill="{INK}" fill-opacity=".8"/>
  <circle class="ping" cx="858" cy="318" r="6" fill="{OK}"/><circle cx="858" cy="318" r="6" fill="{OK}"/>
  <text x="874" y="325" font-family="{SANS}" font-size="19" fill="{FG}">Open to work</text>

  <rect x="812" y="380" width="388" height="180" rx="28" fill="{AC}"/>
  <g class="spin" style="transform-origin:1130px 470px" opacity=".35">
    <circle cx="1130" cy="470" r="52" fill="none" stroke="{INK}" stroke-width="2"/>
    <ellipse cx="1130" cy="470" rx="22" ry="52" fill="none" stroke="{INK}" stroke-width="2"/>
    <line x1="1078" y1="470" x2="1182" y2="470" stroke="{INK}" stroke-width="2"/>
  </g>
  <text x="840" y="452" font-family="{SANS}" font-size="20" fill="{INK}" fill-opacity=".75">Based in</text>
  <text x="838" y="512" font-family="{SERIF}" font-size="58" fill="{INK}">India</text>
  <text x="840" y="540" font-family="{SANS}" font-size="18" fill="{INK}" fill-opacity=".75">UTC +05:30</text>
'''
    return svg(1200, 581, body, "Hi, I'm Nikhil Pratap Singh. I build AI systems that businesses can actually trust. Open to work, based in India.")


def row_b():
    w = 386
    # tile 1: now building (paper)
    t1 = f'''
  <rect x="0" y="0" width="{w}" height="300" rx="28" fill="{PAPER}"/>
  <text x="32" y="58" font-family="{SANS}" font-size="20" fill="#6B655A">Now building</text>
  <text x="30" y="124" font-family="{SERIF}" font-size="50" fill="#1D1B17">OCR Pilot</text>
  <text x="32" y="166" font-family="{SANS}" font-size="20" fill="#4A463F">An OCR API for Indian</text>
  <text x="32" y="194" font-family="{SANS}" font-size="20" fill="#4A463F">paperwork, on plain CPUs.</text>
  <rect x="32" y="234" width="{w - 64}" height="8" rx="4" fill="#DDD5C6"/>
  <rect class="grow" x="32" y="234" width="{w - 64}" height="8" rx="4" fill="{AC}" style="animation-duration:3s"/>
  <text x="32" y="274" font-family="{MONO}" font-size="16" fill="#6B655A">private beta</text>'''
    # tile 2: accuracy
    bars = ""
    for i, (lab, v) in enumerate([("Hindi", 97.8), ("Forms", 97.0), ("Sanskrit", 94.4)]):
        y = 176 + i * 38
        bars += (f'<text x="{w + 21 + 32}" y="{y}" font-family="{SANS}" font-size="17" fill="{MU}">{lab}</text>'
                 f'<text x="{2 * w + 21 - 32}" y="{y}" text-anchor="end" font-family="{SANS}" font-size="17" fill="{FG}">{v}%</text>'
                 f'<rect x="{w + 21 + 32}" y="{y + 9}" width="{w - 64}" height="5" rx="2.5" fill="{LINE}"/>'
                 f'<rect class="grow" style="animation-delay:{.3 + i * .2}s" x="{w + 21 + 32}" y="{y + 9}" width="{(w - 64) * v / 100:.0f}" height="5" rx="2.5" fill="{FG}"/>')
    t2 = f'''
  <rect x="{w + 21}" y="0" width="{w}" height="300" rx="28" fill="{TILE}"/>
  <text x="{w + 53}" y="58" font-family="{SANS}" font-size="20" fill="{MU}">English accuracy</text>
  <text x="{w + 50}" y="132" font-family="{SERIF}" font-size="76" fill="{FG}">99.7<tspan font-size="44" fill="{AC}">%</tspan></text>
  {bars}'''
    # tile 3: stack chips floating
    x0 = 2 * (w + 21)
    rows = [["Python", "FastAPI"], ["PyTorch", "TensorFlow"], ["Postgres", "React"], ["Docker", "TypeScript"]]
    chips = ""
    for r, items in enumerate(rows):
        x = x0 + 32
        for j, t in enumerate(items):
            hi = (r, j) in [(0, 0), (1, 0)]
            c, cw = chip(x, 78 + r * 52, t, fill=FG if hi else None, fg=INK if hi else FG, stroke=FG if hi else LINE, size=19)
            chips += f'<g class="fl" style="animation-delay:{(r * 2 + j) * .45}s">{c}</g>'
            x += cw + 10
    t3 = f'''
  <rect x="{x0}" y="0" width="{w}" height="300" rx="28" fill="{TILE}"/>
  <text x="{x0 + 32}" y="58" font-family="{SANS}" font-size="20" fill="{MU}">Daily tools</text>
  {chips}'''
    return svg(1200, 321, t1 + t2 + t3, "Now building OCR Pilot. 99.7% English, 97.8% Hindi accuracy. Tools: Python, FastAPI, PyTorch, TensorFlow, Postgres, React, Docker, TypeScript.")


def proj_ops():
    import math
    names = ["ingest", "detect", "decide", "approve", "execute", "evaluate"]
    cx, cy, R = 452, 262, 98
    nodes = ""
    for i, n in enumerate(names):
        a = -math.pi / 2 + i * math.pi / 3
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        gate = n == "approve"
        nodes += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="31" fill="{INK}" stroke="{AC if gate else LINE}" stroke-width="1.5"'
                  f'{" stroke-dasharray=\"4 4\"" if gate else ""}/>'
                  f'<text x="{x:.0f}" y="{y + 5:.0f}" text-anchor="middle" font-family="{SANS}" font-size="14" fill="{AC if gate else FG}">{n}</text>')
    body = f'''
  <rect width="590" height="400" rx="28" fill="{TILE}"/>
  <text x="36" y="62" font-family="{SANS}" font-size="19" fill="{MU}">Open source · Python</text>
  <text x="34" y="116" font-family="{SERIF}" font-size="36" fill="{FG}">Autonomous</text>
  <text x="34" y="156" font-family="{SERIF}" font-size="36" fill="{FG}">AI Ops</text>
  <text x="34" y="196" font-family="{SERIF}" font-size="36" fill="{FG}">Manager</text>
  <text x="36" y="246" font-family="{SANS}" font-size="18" fill="{MU}">Agents that detect,</text>
  <text x="36" y="272" font-family="{SANS}" font-size="18" fill="{MU}">decide and wait for</text>
  <text x="36" y="298" font-family="{SANS}" font-size="18" fill="{MU}">your sign-off.</text>
  <text x="36" y="356" font-family="{SANS}" font-size="19" fill="{FG}">View repository <tspan fill="{AC}">→</tspan></text>
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{LINE}" stroke-width="1.5"/>
  {nodes}
  <circle r="7" fill="{AC}"><animateMotion dur="8s" repeatCount="indefinite" keyPoints="0;.5;.5;1" keyTimes="0;.42;.58;1" calcMode="linear"
    path="M{cx} {cy - R} a{R} {R} 0 1 1 0 {2 * R} a{R} {R} 0 1 1 0 {-2 * R}"/></circle>'''
    return svg(600, 421, body, "Autonomous AI Ops Manager. Agents that detect, decide and wait for your sign-off.")


def proj_ocr():
    body = f'''
  <rect width="590" height="400" rx="28" fill="{PAPER}"/>
  <text x="36" y="62" font-family="{SANS}" font-size="19" fill="#6B655A">Private beta · try the demo</text>
  <text x="34" y="116" font-family="{SERIF}" font-size="40" fill="#1D1B17">OCR Pilot</text>
  <text x="36" y="160" font-family="{SANS}" font-size="18" fill="#4A463F">Hindi, English, handwriting,</text>
  <text x="36" y="186" font-family="{SANS}" font-size="18" fill="#4A463F">GST and PAN fields.</text>
  <text x="36" y="356" font-family="{SANS}" font-size="19" fill="#1D1B17">Scan a sample <tspan fill="{AC}">→</tspan></text>
  <g transform="translate(330 56) rotate(3)">
    <rect width="220" height="290" rx="10" fill="#FFFFFF" stroke="#DDD5C6"/>
    <text x="20" y="44" font-family="{SANS}" font-size="20" font-weight="600" fill="#1D1B17">कर बीजक</text>
    <text x="20" y="74" font-family="{SANS}" font-size="14" fill="#4A463F">Sharma Traders</text>
    <line x1="20" y1="92" x2="200" y2="92" stroke="#DDD5C6" stroke-dasharray="4 4"/>
    <text x="20" y="122" font-family="{SANS}" font-size="14" fill="#4A463F">चावल 25 kg</text><text x="200" y="122" text-anchor="end" font-family="{SANS}" font-size="14" fill="#4A463F">₹1,750</text>
    <text x="20" y="150" font-family="{SANS}" font-size="14" fill="#4A463F">तेल 5 L</text><text x="200" y="150" text-anchor="end" font-family="{SANS}" font-size="14" fill="#4A463F">₹830</text>
    <text x="20" y="178" font-family="{SANS}" font-size="14" fill="#4A463F">GST 5%</text><text x="200" y="178" text-anchor="end" font-family="{SANS}" font-size="14" fill="#4A463F">₹129</text>
    <line x1="20" y1="196" x2="200" y2="196" stroke="#DDD5C6" stroke-dasharray="4 4"/>
    <text x="20" y="226" font-family="{SANS}" font-size="16" font-weight="600" fill="#1D1B17">Total</text><text x="200" y="226" text-anchor="end" font-family="{SANS}" font-size="16" font-weight="600" fill="#1D1B17">₹2,709</text>
    <text x="20" y="264" font-family="'Segoe Print','Bradley Hand',cursive" font-size="16" fill="#264A9C">paid in cash</text>
    <rect class="tw" x="12" y="206" width="196" height="30" rx="4" fill="none" stroke="{AC}" stroke-width="1.5"/>
    <rect class="tw" style="animation-delay:.2s" x="12" y="246" width="110" height="28" rx="4" fill="none" stroke="{AC}" stroke-width="1.5"/>
    <g class="scan"><rect x="0" y="10" width="220" height="40" fill="{AC}" fill-opacity=".12"/><rect x="0" y="50" width="220" height="2" fill="{AC}"/></g>
  </g>'''
    return svg(600, 421, f'<g transform="translate(10 0)">{body}</g>', "OCR Pilot. Hindi, English, handwriting, GST and PAN fields. Scan a sample.")


def pill(label, primary=False):
    w = int(len(label) * 11 + 64)
    f, fg = (AC, INK) if primary else (TILE, FG)
    return svg(w, 56, f'<rect x="1" y="1" width="{w - 2}" height="54" rx="27" fill="{f}" stroke="{AC if primary else LINE}" stroke-width="1.5"/>'
               f'<text x="{w / 2}" y="35" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="600" fill="{fg}">{label}</text>', label)


if __name__ == "__main__":
    (OUT / "bento-a.svg").write_text(row_a(), encoding="utf-8")
    (OUT / "bento-b.svg").write_text(row_b(), encoding="utf-8")
    (OUT / "bento-ops.svg").write_text(proj_ops(), encoding="utf-8")
    (OUT / "bento-ocr.svg").write_text(proj_ocr(), encoding="utf-8")
    for name, lab, p in [("portfolio", "Interactive portfolio →", True), ("email", "Email", False), ("linkedin", "LinkedIn", False)]:
        (OUT / f"pill-{name}.svg").write_text(pill(lab, p), encoding="utf-8")
    print("ok")
