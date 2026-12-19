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
    for t in ["Agentic AI", "RAG", "Computer vision", "OCR"]:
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
  <rect x="836" y="298" width="226" height="40" rx="20" fill="{INK}" fill-opacity=".8"/>
  <circle class="ping" cx="858" cy="318" r="6" fill="{OK}"/><circle cx="858" cy="318" r="6" fill="{OK}"/>
  <text x="874" y="325" font-family="{SANS}" font-size="19" fill="{FG}">Open to new roles</text>

  <rect x="812" y="380" width="388" height="180" rx="28" fill="{AC}"/>
  <circle cx="1160" cy="430" r="8" fill="{INK}"/><circle class="ping" cx="1160" cy="430" r="8" fill="{INK}"/>
  <text x="840" y="436" font-family="{SANS}" font-size="20" fill="{INK}" fill-opacity=".75">Currently</text>
  <text x="838" y="486" font-family="{SERIF}" font-size="40" fill="{INK}">AI Software</text>
  <text x="838" y="528" font-family="{SERIF}" font-size="40" fill="{INK}">Engineer</text>
  <text x="1172" y="528" text-anchor="end" font-family="{SANS}" font-size="19" font-weight="600" fill="{INK}">Kalpit Ltd · UK</text>
'''
    return svg(1200, 581, body, "Hi, I'm Nikhil Pratap Singh. I build AI systems that businesses can actually trust. AI Software Engineer at Kalpit Ltd, UK. Based in India.")


def row_b():
    w = 386
    # tile 1: what I do (paper)
    items = [("Agentic systems", "agents with approval gates"), ("RAG and search", "grounded, cited answers"), ("Vision and OCR", "YOLOv8, Indic OCR"), ("Full-stack APIs", "FastAPI, React, TS")]
    rows1 = ""
    for i, (a1, b1) in enumerate(items):
        y = 104 + i * 50
        rows1 += (f'<rect x="32" y="{y - 13}" width="8" height="8" rx="2" fill="{AC}"/>'
                  f'<text x="52" y="{y - 3}" font-family="{SANS}" font-size="19" font-weight="600" fill="#1D1B17">{a1}</text>'
                  f'<text x="52" y="{y + 19}" font-family="{SANS}" font-size="15" fill="#6B655A">{b1}</text>')
    t1 = f'''
  <rect x="0" y="0" width="{w}" height="300" rx="28" fill="{PAPER}"/>
  <text x="32" y="58" font-family="{SANS}" font-size="20" fill="#6B655A">What I do</text>
  {rows1}'''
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
    rows = [["Python", "FastAPI"], ["PyTorch", "YOLOv8"], ["ChromaDB", "React"], ["Docker", "TypeScript"]]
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


def tile(w, h, fill, body):
    return f'<rect width="{w}" height="{h}" rx="28" fill="{fill}"/>{body}'


def head(kicker, title_lines, desc_lines, link, dark=True, y0=62, size=36):
    mu, fg, de = (MU, FG, MU) if dark else ("#6B655A", "#1D1B17", "#4A463F")
    out = f'<text x="36" y="{y0}" font-family="{SANS}" font-size="17" fill="{mu}">{kicker}</text>'
    y = y0 + 52
    for t in title_lines:
        out += f'<text x="34" y="{y}" font-family="{SERIF}" font-size="{size}" fill="{fg}">{t}</text>'
        y += size + 6
    y += 14
    for t in desc_lines:
        out += f'<text x="36" y="{y}" font-family="{SANS}" font-size="18" fill="{de}">{t}</text>'
        y += 26
    out += f'<text x="36" y="366" font-family="{SANS}" font-size="19" fill="{fg}">{link} <tspan fill="{AC}">→</tspan></text>'
    return out


FEAT_STYLE = "<style>.scan2{animation:scan2 3.4s ease-in-out infinite}@keyframes scan2{0%{transform:translateY(0);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translateY(312px);opacity:0}}</style>"


def featured():
    stats = [("99.7%", "printed English"), ("97.8%", "Hindi"), ("97.0%", "forms (XFUND)"), ("18", "stress conditions")]
    st = ""
    for i, (n, l) in enumerate(stats):
        x = 36 + i * 168
        st += (f'<text x="{x}" y="318" font-family="{SERIF}" font-size="44" fill="#1D1B17">{n}</text>'
               f'<text x="{x}" y="346" font-family="{SANS}" font-size="16" fill="#6B655A">{l}</text>')
    chips, x = "", 36
    for t in ["REST API", "MCP server", "Webhooks", "Excel export", "Docker"]:
        c, cw = chip(x, 374, t, fg="#1D1B17", stroke="#CFC6B5", size=16)
        chips += c
        x += cw + 8
    doc = f'''<g transform="translate(800 44) rotate(2.5)">
    <rect width="330" height="360" rx="12" fill="#FFFFFF" stroke="#DDD5C6"/>
    <text x="26" y="52" font-family="{SANS}" font-size="26" font-weight="600" fill="#1D1B17">कर बीजक · Invoice</text>
    <text x="26" y="86" font-family="{SANS}" font-size="17" fill="#4A463F">Sharma Traders, Pune</text>
    <text x="26" y="112" font-family="{MONO}" font-size="14" fill="#6B655A">GSTIN 27ABCDE1234F1Z5</text>
    <line x1="26" y1="132" x2="304" y2="132" stroke="#DDD5C6" stroke-dasharray="4 4"/>
    <text x="26" y="166" font-family="{SANS}" font-size="17" fill="#4A463F">चावल 25 kg</text><text x="304" y="166" text-anchor="end" font-family="{SANS}" font-size="17" fill="#4A463F">₹1,750</text>
    <text x="26" y="198" font-family="{SANS}" font-size="17" fill="#4A463F">तेल 5 L</text><text x="304" y="198" text-anchor="end" font-family="{SANS}" font-size="17" fill="#4A463F">₹830</text>
    <text x="26" y="230" font-family="{SANS}" font-size="17" fill="#4A463F">CGST + SGST 5%</text><text x="304" y="230" text-anchor="end" font-family="{SANS}" font-size="17" fill="#4A463F">₹129</text>
    <line x1="26" y1="252" x2="304" y2="252" stroke="#DDD5C6" stroke-dasharray="4 4"/>
    <text x="26" y="288" font-family="{SANS}" font-size="20" font-weight="600" fill="#1D1B17">Total</text><text x="304" y="288" text-anchor="end" font-family="{SANS}" font-size="20" font-weight="600" fill="#1D1B17">₹2,709</text>
    <text x="26" y="332" font-family="'Segoe Print','Bradley Hand',cursive" font-size="19" fill="#264A9C">paid in cash, 14/12</text>
    <rect class="tw" x="16" y="96" width="210" height="24" rx="4" fill="none" stroke="{AC}" stroke-width="1.5"/>
    <rect class="tw" style="animation-delay:.15s" x="16" y="262" width="298" height="36" rx="4" fill="none" stroke="{AC}" stroke-width="1.5"/>
    <rect class="tw" style="animation-delay:.3s" x="16" y="308" width="200" height="34" rx="4" fill="none" stroke="{AC}" stroke-width="1.5"/>
    <g class="scan2"><rect x="0" y="0" width="330" height="46" fill="{AC}" fill-opacity=".12"/><rect x="0" y="46" width="330" height="2.5" fill="{AC}"/></g>
  </g>'''
    body = f'''<text x="36" y="62" font-family="{SANS}" font-size="18" fill="#6B655A">Flagship · private beta · Python, ONNX, CPU only</text>
  <text x="34" y="128" font-family="{SERIF}" font-size="62" fill="#1D1B17">OCR Pilot</text>
  <text x="36" y="176" font-family="{SANS}" font-size="21" fill="#4A463F">Production OCR for Indian paperwork. Hindi, English and</text>
  <text x="36" y="204" font-family="{SANS}" font-size="21" fill="#4A463F">Sanskrit, handwriting, GST and PAN fields, on a plain CPU.</text>
  <text x="36" y="232" font-family="{SANS}" font-size="21" fill="#4A463F">Returns JSON, Markdown or Excel.</text>
  {st}{chips}{doc}'''
    return svg(1200, 461, FEAT_STYLE + tile(1200, 440, PAPER, body),
               "Flagship: OCR Pilot. Production OCR for Indian paperwork. 99.7% printed English, 97.8% Hindi, 97.0% forms.")


def p_specrag():
    vis = f'''<g font-family="{MONO}" font-size="14" text-anchor="middle">
    <rect x="262" y="150" width="96" height="34" rx="8" fill="{INK}" stroke="{LINE}"/><text x="310" y="172" fill="{FG}">dense</text>
    <rect x="262" y="206" width="96" height="34" rx="8" fill="{INK}" stroke="{LINE}"/><text x="310" y="228" fill="{FG}">BM25</text>
    <path d="M358 167 C 378 167, 378 190, 394 190 M358 223 C 378 223, 378 200, 394 200" fill="none" stroke="{MU}" stroke-width="1.5"/>
    <rect x="394" y="178" width="150" height="34" rx="8" fill="{INK}" stroke="{LINE}"/><text x="469" y="200" fill="{FG}">RRF + rerank</text>
    <path d="M469 212 V232" stroke="{MU}" stroke-width="1.5"/>
    <rect x="394" y="232" width="150" height="34" rx="8" fill="{INK}" stroke="{AC}" stroke-dasharray="4 4"/><text x="469" y="254" fill="{AC}">relevance gate</text>
    <path d="M469 266 V286" stroke="{MU}" stroke-width="1.5"/>
    <rect x="394" y="286" width="150" height="34" rx="8" fill="{INK}" stroke="{LINE}"/><text x="469" y="308" fill="{FG}">NLI verify</text>
  </g>
  <circle r="5" fill="{AC}"><animateMotion dur="3.2s" repeatCount="indefinite" path="M358 167 C 378 167, 378 190, 394 195 H469 V303"/></circle>
  <g font-family="{SANS}" font-size="14" text-anchor="middle">
    <rect x="262" y="338" width="90" height="26" rx="13" fill="{OK}" fill-opacity=".15"/><text x="307" y="356" fill="{OK}">grounded</text>
    <rect x="360" y="338" width="74" height="26" rx="13" fill="#D29922" fill-opacity=".15"/><text x="397" y="356" fill="#D29922">partial</text>
    <rect x="442" y="338" width="82" height="26" rx="13" fill="{AC}" fill-opacity=".15"/><text x="483" y="356" fill="{AC}">refused</text>
  </g>'''
    body = head("RAG · PyTorch, ChromaDB, FastAPI", ["SpecRAG"], ["Cited answers over", "15 official 5G specs.", "9,577 chunks indexed.", "Refuses rather than", "hallucinates."], "Repository")
    return svg(600, 421, tile(590, 400, TILE, body + vis), "SpecRAG: retrieval-augmented answers over 3GPP Release-18 specs with hybrid search and NLI verification.")


def p_retail():
    body = head("Agentic vision · Python, FastAPI", ["Retail Loss", "Prevention"], ["Camera events checked", "against POS scans.", "Every alert explained", "as a reasoning chain."], "Repository")
    vis = f'''<g transform="translate(266 96)">
    <rect width="292" height="200" rx="10" fill="{INK}" stroke="{LINE}"/>
    <rect x="12" y="12" width="120" height="80" rx="6" fill="none" stroke="{LINE}" stroke-dasharray="3 4"/><text x="20" y="32" font-family="{MONO}" font-size="12" fill="{MU}">aisle</text>
    <rect x="160" y="12" width="120" height="80" rx="6" fill="none" stroke="{LINE}" stroke-dasharray="3 4"/><text x="168" y="32" font-family="{MONO}" font-size="12" fill="{MU}">checkout</text>
    <rect x="160" y="106" width="120" height="80" rx="6" fill="none" stroke="{AC}" stroke-dasharray="3 4"/><text x="168" y="126" font-family="{MONO}" font-size="12" fill="{AC}">exit</text>
    <path d="M60 70 C 80 140, 150 160, 220 152" fill="none" stroke="{MU}" stroke-width="1.5" stroke-dasharray="2 5"/>
    <g><rect x="-15" y="-22" width="30" height="44" rx="4" fill="none" stroke="{AC}" stroke-width="2"/><circle r="5" fill="{FG}"/>
      <animateMotion dur="5s" repeatCount="indefinite" path="M60 70 C 80 140, 150 160, 220 152"/></g>
    <text x="12" y="186" font-family="{MONO}" font-size="12" fill="{OK}">POS: no scan</text>
  </g>
  <text x="266" y="330" font-family="{MONO}" font-size="12.5" fill="{MU}">pickup → conceal → exit → POS → verdict</text>'''
    return svg(600, 421, f'<g transform="translate(10 0)">{tile(590, 400, TILE, body + vis)}</g>', "Retail loss prevention: vision events, zone trajectories and POS cross-checks with explainable verdicts.")


def p_procure():
    bars = ""
    for i, (n, v) in enumerate([("Supplier A", 92), ("Supplier C", 81), ("Supplier B", 64)]):
        y = 196 + i * 50
        bars += (f'<text x="276" y="{y}" font-family="{SANS}" font-size="15" fill="#1D1B17">{n}</text>'
                 f'<text x="556" y="{y}" text-anchor="end" font-family="{SANS}" font-size="15" fill="#1D1B17">{v}</text>'
                 f'<rect x="276" y="{y + 10}" width="280" height="7" rx="3.5" fill="#DDD5C6"/>'
                 f'<rect class="grow" style="animation-delay:{.4 + i * .25}s" x="276" y="{y + 10}" width="{280 * v / 100:.0f}" height="7" rx="3.5" fill="{AC if i == 0 else "#1D1B17"}"/>')
    vis = f'''<rect x="262" y="98" width="304" height="52" rx="10" fill="#FFFFFF" stroke="#DDD5C6"/>
  <text x="278" y="130" font-family="'Segoe Print','Bradley Hand',cursive" font-size="15" fill="#264A9C">need 500 steel brackets, M8…</text>
  {bars}'''
    body = head("Full-stack · TypeScript, React, Prisma", ["ProcureForge", "AI"], ["Rough notes become an", "RFQ spec; suppliers", "are ranked with", "reasons."], "Repository", dark=False)
    return svg(600, 421, tile(590, 400, PAPER, body + vis), "ProcureForge AI: drafts RFQ specs from notes and ranks suppliers with a rationale.")


def p_ops():
    import math
    names = ["ingest", "detect", "decide", "approve", "execute", "evaluate"]
    cx, cy, R = 452, 222, 98
    nodes = ""
    for i, n in enumerate(names):
        a = -math.pi / 2 + i * math.pi / 3
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        gate = n == "approve"
        dash = ' stroke-dasharray="4 4"' if gate else ""
        col = AC if gate else LINE
        tcol = AC if gate else FG
        nodes += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="31" fill="{INK}" stroke="{col}" stroke-width="1.5"{dash}/>'
                  f'<text x="{x:.0f}" y="{y + 5:.0f}" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{tcol}">{n}</text>')
    vis = (f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{LINE}" stroke-width="1.5"/>{nodes}'
           f'<circle r="7" fill="{AC}"><animateMotion dur="8s" repeatCount="indefinite" keyPoints="0;.5;.5;1" keyTimes="0;.42;.58;1" calcMode="linear" '
           f'path="M{cx} {cy - R} a{R} {R} 0 1 1 0 {2 * R} a{R} {R} 0 1 1 0 {-2 * R}"/></circle>')
    body = head("Agentic AI · Python, FastAPI, React", ["AI Ops", "Manager"], ["Detects issues, decides", "with rules + ML +", "reasoning, waits for", "sign-off, then learns."], "Repository")
    return svg(600, 421, f'<g transform="translate(10 0)">{tile(590, 400, TILE, body + vis)}</g>', "Autonomous AI Ops Manager: agents that detect, decide, wait for approval and learn from outcomes.")


def timeline():
    steps = [("2022", "B.Tech CSE", "Lovely Professional Univ."),
             ("2025", "ML projects", "SQL, vision, RAG"),
             ("Mar 2026", "Infinity Assurance", "Software Engineer, AI/ML"),
             ("Mid 2026", "Agents and voice", "AI Ops, Bheem Radio")]
    x0, x1, y = 110, 730, 150
    step = (x1 - x0) / (len(steps) - 1)
    parts = [f'<rect width="1200" height="300" rx="28" fill="{TILE}"/>',
             f'<text x="36" y="58" font-family="{SANS}" font-size="20" fill="{MU}">Journey</text>',
             f'<line x1="{x0}" y1="{y}" x2="850" y2="{y}" stroke="{LINE}" stroke-width="2"/>',
             f'<line x1="{x0}" y1="{y}" x2="850" y2="{y}" stroke="{AC}" stroke-width="2" style="stroke-dasharray:800;stroke-dashoffset:800;animation:draw 2.2s .2s ease-out forwards"/>']
    for i, (when, what, detail) in enumerate(steps):
        x = x0 + i * step
        d = .3 + i * .4
        parts.append(f'<circle class="u" style="animation-delay:{d}s" cx="{x:.0f}" cy="{y}" r="7" fill="{INK}" stroke="{AC}" stroke-width="2"/>')
        parts.append(f'<g class="u" style="animation-delay:{d + .1}s" text-anchor="middle">'
                     f'<text x="{x:.0f}" y="{y - 26}" font-family="{MONO}" font-size="16" fill="{MU}">{when}</text>'
                     f'<text x="{x:.0f}" y="{y + 50}" font-family="{SERIF}" font-size="26" fill="{FG}">{what}</text>'
                     f'<text x="{x:.0f}" y="{y + 80}" font-family="{SANS}" font-size="16" fill="{MU}">{detail}</text></g>')
    parts.append(f'''<g class="u" style="animation-delay:2s">
  <rect x="870" y="24" width="306" height="252" rx="22" fill="{AC}"/>
  <circle cx="1140" cy="60" r="7" fill="{INK}"/><circle class="ping" cx="1140" cy="60" r="7" fill="{INK}"/>
  <text x="896" y="68" font-family="{MONO}" font-size="16" fill="{INK}">Sep 2026 – now</text>
  <text x="894" y="130" font-family="{SERIF}" font-size="34" fill="{INK}">AI Software</text>
  <text x="894" y="170" font-family="{SERIF}" font-size="34" fill="{INK}">Engineer</text>
  <text x="896" y="210" font-family="{SANS}" font-size="19" font-weight="600" fill="{INK}">Kalpit Ltd · UK</text>
  <text x="896" y="246" font-family="{SANS}" font-size="16" fill="{INK}" fill-opacity=".75">and building OCR Pilot</text></g>''')
    return svg(1200, 321, "".join(parts), "Journey: 2022 B.Tech CSE at LPU, March 2026 Software Engineer AI/ML at Infinity Assurance, September 2026 AI Software Engineer at Kalpit Ltd, UK.")

def pill(label, primary=False):
    w = int(len(label) * 11 + 64)
    f, fg = (AC, INK) if primary else (TILE, FG)
    return svg(w, 56, f'<rect x="1" y="1" width="{w - 2}" height="54" rx="27" fill="{f}" stroke="{AC if primary else LINE}" stroke-width="1.5"/>'
               f'<text x="{w / 2}" y="35" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="600" fill="{fg}">{label}</text>', label)


if __name__ == "__main__":
    (OUT / "bento-a.svg").write_text(row_a(), encoding="utf-8")
    (OUT / "bento-b.svg").write_text(row_b(), encoding="utf-8")
    (OUT / "timeline.svg").write_text(timeline(), encoding="utf-8")
    (OUT / "feat-ocr.svg").write_text(featured(), encoding="utf-8")
    for n, f in [("specrag", p_specrag), ("retail", p_retail), ("procure", p_procure), ("ops", p_ops)]:
        (OUT / f"proj-{n}.svg").write_text(f(), encoding="utf-8")
    for name, lab, p in [("portfolio", "Interactive portfolio →", True), ("email", "Email", False), ("linkedin", "LinkedIn", False)]:
        (OUT / f"pill-{name}.svg").write_text(pill(lab, p), encoding="utf-8")
    print("ok")
