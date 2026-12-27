"""Builds the graphics of the profile README into assets/p.

    pip install fonttools brotli uharfbuzz
    python .github/scripts/build.py

Each strip comes in two layouts: wide for desktop, narrow (-m) for phones.
The live strip is made by live.py, which runs every day in Actions.
"""
import math
import random
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen

from draw import BLACK, BONE, CAP, DIM, GREY, LINE, RED, Doc, _inst, outline, save_glyphs, shape, width


def ink(ch, wd, wght):
    """Left and right sidebearing of a letter."""
    gs = _inst("a", wght, wd)[0]
    g = shape(ch, wght, wd)
    b = BoundsPen(gs)
    gs[g[0][0][1]].draw(b)
    return b.bounds[0], g[1] - b.bounds[2]


# the name -------------------------------------------------------------------
def wall(doc, words, x, y, w, size, gap, fill, dur, wght=800, steps=6):
    """Words set to one width while a wide letter travels through each of them."""
    def adv(ch, wd):
        return shape(ch, wght, wd)[1] * size / 1000

    for r, word in enumerate(words):
        base = y + r * (size * CAP + gap)
        n, frames = len(word), []
        for st in range(steps):
            foc = (st + r * 2) % n
            def layout(t, hi):
                ws = []
                for i in range(n):
                    dist = min(abs(i - foc), n - abs(i - foc))
                    ws.append(hi if dist == 0 else min(125, max(62, t + (hi - t) * (.35 if dist == 1 else 0))))
                return ws
            hi = 125
            while True:
                lo_t, hi_t = 62, 125
                for _ in range(24):
                    m = (lo_t + hi_t) / 2
                    if sum(adv(c, v) for c, v in zip(word, layout(m, hi))) > w:
                        hi_t = m
                    else:
                        lo_t = m
                ws = layout(lo_t, hi)
                tot = sum(adv(c, v) for c, v in zip(word, ws))
                if tot <= w + 1 or hi < 70:
                    break
                hi -= 3
            # hang the outer letters so the ink, not the sidebearing, meets the margin
            l, rr = ink(word[0], ws[0], wght)[0] * size / 1000, ink(word[-1], ws[-1], wght)[1] * size / 1000
            sp = (w + l + rr - tot) / (n - 1)
            px, d = x - l, ""
            for c, v in zip(word, ws):
                d += outline(c, px, base, size, wght, v)
                px += adv(c, v) + sp
            frames.append(d)
        # hold each pose, then glide to the next
        ds, ts = [], []
        for i in range(steps):
            ds += [frames[i], frames[i]]
            ts += [i / steps, (i + .42) / steps]
        ds.append(frames[0])
        ts.append(1)
        doc.add(doc.morph(ds, fill, dur, ts))
    return y + (len(words) - 1) * (size * CAP + gap)


def arrow(x, y, s, col, sw=3):
    return f'<path d="M{x} {y}L{x + s} {y - s}M{x + s * .22:.1f} {y - s}H{x + s}V{y - s * .22:.1f}" fill="none" stroke="{col}" stroke-width="{sw}"/>'


def hero(m):
    W = 600 if m else 1200
    p = 28 if m else 48
    size, gap = (176, 14) if m else (330, 24)
    top = 104 if m else 118
    cap = size * CAP
    H = int(top + 3 * cap + 2 * gap + (236 if m else 210))
    d = Doc(W, H, "Nikhil Pratap Singh, AI software engineer. I build AI that does real work and says when it is not sure. Open the portfolio.", RED, 18)
    s = 25 if m else 26
    d.add(d.text(p, 58 if m else 66, "AI software engineer", s, BLACK, 640))
    d.add(d.text(W - p, 58 if m else 66, "New Delhi" if m else "New Delhi, India", s, BLACK, 640, anchor="end"))
    b = wall(d, ["NIKHIL", "PRATAP", "SINGH"], p, top + cap, W - 2 * p, size, gap, BLACK, 18)
    t, y = d.para(p, b + (62 if m else 72), "I build AI that does real work: it reads paperwork, watches stores and judges payments, and it says so when it is not sure.",
                  29 if m else 32, W - 2 * p if m else 690, 1.3, fill=BLACK, wght=560)
    d.add(t)
    c = d.key({0: "transform:none", 60: "transform:none", 70: "transform:translate(12px,-12px)", 80: "transform:none", 100: "transform:none"}, 6)
    if m:
        yy = y + 62
        d.h = round(yy + 44)
        d.add(d.text(p, yy, "Open the portfolio", 29, BLACK, 760), f'<g class="{c}">{arrow(p + width("Open the portfolio", 29, wght=760) + 16, yy - 1, 18, BLACK, 4)}</g>')
    else:
        yy = b + 72
        d.add(d.text(W - p - 46, yy, "Open the portfolio", 34, BLACK, 760, anchor="end"), f'<g class="{c}">{arrow(W - p - 28, yy - 1, 22, BLACK, 4.5)}</g>')
    return d


# project strips --------------------------------------------------------------
def strip(m, name, line, facts, scene, label, lines=None, flip=False):
    W, H = (600, 0) if m else (1200, 500)
    p = 28 if m else 48
    d = Doc(W, H, label, BLACK, 14)
    q = 690 if flip and not m else p  # left edge of the words
    size = 70 if m else 84
    y = 92 if m else 120
    for i, l in enumerate(lines or [name]):
        d.add(d.title(q - 3, y + i * size * .92, l, size, maxw=W - 2 * p - 30 if m else 465))
    y += (len(lines or [name]) - 1) * size * .92
    t, y2 = d.para(q, y + (52 if m else 60), line, 27 if m else 28, W - 2 * p if m else 455, 1.36, fill=GREY, wght=440)
    d.add(t)
    if m:
        H = d.h = round(y2 + 40 + 440 + 24)
    if not m:
        d.add(d.text(q, H - 44, facts, 23, BONE, 600))
        c = d.key({0: "transform:none", 70: "transform:none", 78: "transform:translate(9px,-9px)", 86: "transform:none", 100: "transform:none"}, 7)
        d.add(f'<g class="{c}">{arrow(q + width(facts, 23, wght=600) + 16, H - 45, 15, RED, 3)}</g>')
    d.add(f'<g transform="translate({20 if m else 48 if flip else 590} {H - 440 - 24 if m else 40})">')
    scene(d)
    d.add("</g>")
    return d.on_paper() if flip else d


def s_ocr(d):
    """A crumpled receipt: the scan bar flattens the page, line by line, and the values come out."""
    x0, y0, w, h = 10, 0, 330, 420
    rows = [("कर बीजक", 34, "d", 46), ("Sharma Traders, Pune", 21, "a", 92), ("GSTIN 27ABCDE1234F1Z5", 17, "a", 124),
            ("चावल 25 kg", 23, "d", 186, "1,750.00"), ("तेल 5 L", 23, "d", 226, "830.00"), ("CGST + SGST 5%", 19, "a", 266, "129.00"), ("Total", 27, "a", 334, "2,709.00")]

    def bend(x, y):
        u, v = (x - x0) / w, (y - y0) / h
        return x + 11 * math.sin(v * 7.2 + 1) + 5 * math.sin(v * 19), y + 13 * math.sin(u * 5.6 + v * 3) + 5 * math.sin(u * 13 + v * 11)

    def page(warp):
        o = []
        n = 40
        edge = ([(x0 + w * i / n, y0) for i in range(n)] + [(x0 + w, y0 + h * i / n) for i in range(n)]
                + [(x0 + w - w * i / n, y0 + h) for i in range(n)] + [(x0, y0 + h - h * i / n) for i in range(n)])
        e = [warp(*q) if warp else q for q in edge]
        o.append(f'<path fill="{BONE if not warp else "#c9c4ba"}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in e) + 'Z"/>')
        t = ""
        for r in rows:
            s, sz, f, yy = r[:4]
            wg = 700 if sz > 25 else 520
            t += outline(s, x0 + 24, y0 + yy, sz, wg, 100, f, warp=warp)
            if len(r) > 4:
                t += outline(r[4], x0 + w - 24 - width(r[4], sz, wght=wg), y0 + yy, sz, wg, 100, "a", warp=warp)
        o.append(f'<path fill="{BLACK}" d="{t}"/>')
        for yy in (148, 296):
            pts = [(x0 + 24 + (w - 48) * i / 30, y0 + yy) for i in range(31)]
            pts = [warp(*q) if warp else q for q in pts]
            o.append('<path fill="none" stroke="#0b0b0b" stroke-opacity=".35" stroke-width="1.5" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + '"/>')
        return "".join(o)

    L = 14
    down = {0: "transform:translateY(-470px)", 8: "transform:translateY(-470px)", 46: "transform:none", 92: "transform:none", 99: "transform:translateY(-470px)", 100: "transform:translateY(-470px)"}
    up = {0: "transform:none", 8: "transform:none", 46: "transform:translateY(470px)", 92: "transform:translateY(470px)", 99: "transform:none", 100: "transform:none"}
    lin = "cubic-bezier(.45,0,.55,1)"
    a, b = d.key(down, L, -7, lin), d.key(up, L, -7, lin)
    d.add(f'<clipPath id="flat"><rect class="{a}" x="-14" y="-32" width="384" height="470"/></clipPath>'
          f'<clipPath id="raw"><rect class="{b}" x="-14" y="-32" width="384" height="470"/></clipPath>')
    # the raw copy sits under the bar only; by default (no motion) the flat page is shown
    hid = d.key({0: "opacity:1", 100: "opacity:1"}, L)
    d.add(f'<g opacity="0" class="{hid}"><g clip-path="url(#raw)">{page(bend)}</g></g><g clip-path="url(#flat)">{page(None)}')
    for i, r in enumerate(rows):
        yy, sz = r[3], r[1]
        t = 8 + 38 * (yy / h)
        c = d.key({0: "opacity:0", round(t, 1): "opacity:0", round(t + 3, 1): "opacity:1", 92: "opacity:1", 99: "opacity:0", 100: "opacity:0"}, L, -7, "linear")
        ww = (w - 34) if len(r) > 4 else width(r[0], sz, wght=700 if sz > 25 else 520, font=r[2]) + 14
        d.add(f'<rect class="{c}" x="{x0 + 17}" y="{y0 + yy - sz * .92:.1f}" width="{ww:.1f}" height="{sz * 1.26:.1f}" fill="none" stroke="{RED}" stroke-width="2"/>')
    d.add("</g>")
    bar = d.key({0: "transform:translateY(-470px);opacity:0", 7: "transform:translateY(-470px);opacity:0", 8: "transform:translateY(-470px);opacity:1", 46: "transform:none;opacity:1", 49: "transform:none;opacity:0", 100: "transform:none;opacity:0"}, L, -7, lin)
    d.add(f'<rect class="{bar}" x="-6" y="436" width="366" height="4" fill="{RED}" opacity="0"/>')
    out = [("Seller", "Sharma Traders", 92), ("GSTIN", "checksum valid", 124), ("Items", "2 read", 226), ("Total", "₹2,709.00", 334), ("", "sum checked", 372)]
    ys = [70, 140, 210, 292, 326]
    for (k, v, at), yy in zip(out, ys):
        t = 8 + 38 * min(1, at / h) + 2
        c = d.key({0: "opacity:0;transform:translateX(-18px)", round(t, 1): "opacity:0;transform:translateX(-18px)", round(t + 5, 1): "opacity:1;transform:none", 92: "opacity:1;transform:none", 98: "opacity:0;transform:none", 100: "opacity:0;transform:translateX(-18px)"}, L, -7)
        big = k == "Total"
        d.add(f'<g class="{c}">' + (d.text(392, yy, k, 20, GREY, 440) if k else "") +
              (d.text(392, yy + (40 if big else 27), v, 36 if big else 23, RED if big else BONE, 720 if big else 600) if k else d.text(392, yy + 34, v, 21, GREY, 440)) + "</g>")


def s_spec(d):
    """Relevance of every passage as a skyline. One question clears the gate, the other does not."""
    L, n = 14, 74
    rnd = random.Random(5)
    base, x0, step = 330, 0, 560 / 74
    gate = 196
    hit = {19: 1.0, 20: .72, 36: .82, 51: .76}
    d.add(f'<rect x="0" y="{base + 6}" width="560" height="1.5" fill="{DIM}"/>')
    for i in range(n):
        near = max(math.exp(-((i - k) / 2.2) ** 2) * v for k, v in hit.items())
        a = hit.get(i) and 150 + 110 * hit[i] or 14 + 80 * near + rnd.random() * 44
        b = 10 + rnd.random() ** 1.6 * 84
        idle = 8 + 10 * (.5 + .5 * math.sin(i * .5))
        q = i / n * 7
        k = lambda v: f"transform:scaleY({v / 260:.3f})"
        c = d.key({0: k(idle), round(6 + q, 1): k(idle), round(16 + q, 1): k(a), 44: k(a), round(47 + q / 3, 1): k(idle), round(56 + q, 1): k(idle), round(65 + q, 1): k(b), 94: k(b), 100: k(idle)}, L, -4.2, origin=(0, base))
        d.add(f'<rect class="{c}" x="{x0 + i * step:.1f}" y="{base - 260}" width="{step - 3:.1f}" height="260" fill="{RED if i in hit else BONE}"/>')
    d.add(f'<path d="M0 {gate}H560" stroke="{BONE}" stroke-width="2" stroke-dasharray="2 7"/>', d.text(560, gate - 12, "relevance gate", 19, GREY, 440, anchor="end"))
    on = {0: "opacity:0;transform:translateY(10px)", 3: "opacity:1;transform:none", 46: "opacity:1;transform:none", 49: "opacity:0;transform:none", 100: "opacity:0;transform:translateY(10px)"}
    of = {0: "opacity:0;transform:translateY(10px)", 50: "opacity:0;transform:translateY(10px)", 54: "opacity:1;transform:none", 95: "opacity:1;transform:none", 98: "opacity:0;transform:none", 100: "opacity:0;transform:translateY(10px)"}
    A, B = d.key(on, L, -4.2), d.key(of, L, -4.2)
    a2 = d.key({0: "opacity:0", 22: "opacity:0", 27: "opacity:1", 46: "opacity:1", 49: "opacity:0", 100: "opacity:0"}, L, -4.2, "linear")
    b2 = d.key({0: "opacity:0", 72: "opacity:0", 77: "opacity:1", 95: "opacity:1", 98: "opacity:0", 100: "opacity:0"}, L, -4.2, "linear")
    d.add(f'<g class="{A}">{d.text(0, 26, "What happens when T310 expires?", 27, BONE, 600)}</g>',
          f'<g class="{B}" opacity="0">{d.text(0, 26, "What is a good pizza dough recipe?", 27, BONE, 600)}</g>',
          f'<g class="{a2}">{d.text(0, 384, "Radio link failure.", 25, BONE, 600)}{d.text(0 + width("Radio link failure.", 25, wght=600) + 14, 384, "TS 38.331, cited", 25, RED, 600)}</g>',
          f'<g class="{b2}" opacity="0">{d.text(0, 384, "Not in the specs. No answer given.", 25, BONE, 600)}</g>')


def s_retail(d):
    """A shop floor in line work: a path, a camera, and a till that saw no sale."""
    L = 14
    cx, cy, a, b = 232, 84, .74, .43

    def P(x, y, z=0):
        return cx + (x - y) * a, cy + (x + y) * b - z

    def poly(pts, **k):
        at = " ".join(f'{q.replace("_", "-")}="{v}"' for q, v in k.items())
        return f'<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f'Z" {at}/>'
    X, Y = 340, 300
    d.add(poly([P(0, 0), P(X, 0), P(X, Y), P(0, Y)], fill="#141312", stroke=DIM, stroke_width=1.5))
    for i in range(1, 9):
        q = i / 9
        d.add(f'<path d="M{P(X * q, 0)[0]:.1f} {P(X * q, 0)[1]:.1f}L{P(X * q, Y)[0]:.1f} {P(X * q, Y)[1]:.1f}M{P(0, Y * q)[0]:.1f} {P(0, Y * q)[1]:.1f}L{P(X, Y * q)[0]:.1f} {P(X, Y * q)[1]:.1f}" stroke="{LINE}" stroke-width="1"/>')

    def box(x, y, w, h, z, hot=False):
        s = dict(stroke=RED if hot else BONE, stroke_width=1.6, stroke_linejoin="round")
        o = poly([P(x, y + h, 0), P(x + w, y + h, 0), P(x + w, y + h, z), P(x, y + h, z)], fill="#1b1a18", **s)
        o += poly([P(x + w, y, 0), P(x + w, y + h, 0), P(x + w, y + h, z), P(x + w, y, z)], fill="#232220", **s)
        o += poly([P(x, y, z), P(x + w, y, z), P(x + w, y + h, z), P(x, y + h, z)], fill="#2d2b28", **s)
        for i in (1, 2):
            zz = z * i / 3
            p1, p2, p3 = P(x, y + h, zz), P(x + w, y + h, zz), P(x + w, y, zz)
            o += f'<path d="M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}L{p3[0]:.1f} {p3[1]:.1f}" fill="none" stroke="{BONE}" stroke-opacity=".35" stroke-width="1"/>'
        return o
    # camera cone, sweeping over the floor
    cam = P(0, 0, 96)
    cones = []
    for t in (.1, .34, .58, .34, .1):
        ang = t * math.pi / 2
        r = 300
        q1, q2 = [P(min(X, max(0, r * math.cos(ang + k))), min(Y, max(0, r * math.sin(ang + k)))) for k in (-.2, .2)]
        cones.append(f"M{cam[0]:.1f} {cam[1]:.1f}L{q1[0]:.1f} {q1[1]:.1f}L{q2[0]:.1f} {q2[1]:.1f}Z")
    d.add(box(60, 40, 200, 26, 52), box(60, 116, 200, 26, 52))
    cone = d.morph(cones, RED, L).replace('fill="', 'fill-opacity=".16" fill="', 1)
    route = [(330, 250), (292, 250), (292, 92), (200, 92), (150, 92), (292, 92), (292, 180), (292, 280), (262, 300)]
    pts = [P(*q) for q in route]
    ln = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    dr = d.key({0: f"stroke-dashoffset:{ln:.0f}", 6: f"stroke-dashoffset:{ln:.0f}", 56: "stroke-dashoffset:0", 93: "stroke-dashoffset:0;opacity:1", 98: "stroke-dashoffset:0;opacity:0", 100: f"stroke-dashoffset:{ln:.0f};opacity:0"}, L, -7.5, "linear")
    cum, acc = [0], 0
    for p, q in zip(pts, pts[1:]):
        acc += math.dist(p, q)
        cum.append(acc)
    fr = {0: (0, pts[0]), }
    mv = {0: f"transform:translate({pts[0][0]:.1f}px,{pts[0][1]:.1f}px);opacity:0", 6: f"transform:translate({pts[0][0]:.1f}px,{pts[0][1]:.1f}px);opacity:1"}
    for c, q in zip(cum[1:], pts[1:]):
        mv[round(6 + 50 * c / ln, 2)] = f"transform:translate({q[0]:.1f}px,{q[1]:.1f}px);opacity:1"
    mv[93] = mv[56.0]
    mv[98] = mv[100] = mv[56.0].replace("opacity:1", "opacity:0")
    mc = d.key(mv, L, -7.5, "linear")
    d.add(f'<path class="{dr}" d="{path}" fill="none" stroke="{RED}" stroke-width="3.5" stroke-linejoin="round" stroke-dasharray="{ln:.0f}"/>',
          box(60, 206, 150, 26, 52), box(236, 214, 34, 56, 30), cone,
          f'<circle cx="{cam[0]:.1f}" cy="{cam[1]:.1f}" r="5" fill="{RED}"/><path d="M{cam[0]:.1f} {cam[1]:.1f}V{P(0, 0)[1]:.1f}" stroke="{DIM}" stroke-width="2"/>',
          f'<g class="{mc}" transform="translate({pts[-1][0]:.1f} {pts[-1][1]:.1f})"><circle r="9" fill="{BONE}"/><circle r="15" fill="none" stroke="{BONE}" stroke-width="1.5"/></g>')
    pick = P(150, 92, 0)
    for i, (t, big, small, x, y) in enumerate([(26, "Item picked", "aisle 2", 418, 24), (50, "Till checked", "no sale found", 418, 100), (62, "Sent for review", "ranked by value", 418, 360)]):
        c = d.key({0: "opacity:0;transform:translateX(16px)", t: "opacity:0;transform:translateX(16px)", t + 5: "opacity:1;transform:none", 93: "opacity:1;transform:none", 98: "opacity:0;transform:none", 100: "opacity:0;transform:translateX(16px)"}, L, -7.5)
        d.add(f'<g class="{c}">{d.text(x, y, big, 23, RED if i == 2 else BONE, 640)}{d.text(x, y + 27, small, 20, GREY, 440)}</g>')


def s_fraud(d):
    """Payments land on a plane of amount and risk; the cost rule cuts it into three answers."""
    L = 14
    W, H, x0, y0 = 540, 330, 10, 10

    def f1(u):
        return min(.97, .05 + .085 / (u + .1))

    def f2(u):
        return min(.985, .30 + .16 / (u + .22))
    X, Y = (lambda u: x0 + u * W), (lambda v: y0 + H - v * H)
    U = [i / 60 for i in range(61)]

    def area(f, g):
        return "M" + "L".join(f"{X(u):.1f} {Y(f(u)):.1f}" for u in U) + "L" + "L".join(f"{X(u):.1f} {Y(g(u)):.1f}" for u in reversed(U)) + "Z"
    d.add(f'<path d="{area(f1, f2)}" fill="#1d1c1a"/><path d="{area(f2, lambda u: 1)}" fill="{RED}" fill-opacity=".17"/>')
    for f in (f1, f2):
        d.add('<path fill="none" stroke="%s" stroke-width="2.5" d="M%s"/>' % (RED if f is f2 else BONE, "L".join(f"{X(u):.1f} {Y(f(u)):.1f}" for u in U)))
    d.add(f'<path d="M{x0} {y0}V{y0 + H}H{x0 + W}" fill="none" stroke="{DIM}" stroke-width="1.5"/>')
    rnd = random.Random(11)
    for i in range(130):
        u = rnd.random() ** 1.3
        v = min(.97, rnd.betavariate(.7, 3.4) if rnd.random() < .8 else .45 + .5 * rnd.random())
        v = max(.02, v)
        col = BONE if v < f1(u) else (GREY if v < f2(u) else RED)
        t = round(2 + 52 * i / 130, 1)
        c = d.key({0: "opacity:0;transform:translateY(-46px)", t: "opacity:0;transform:translateY(-46px)", round(t + 4, 1): "opacity:1;transform:none", 90: "opacity:1;transform:none", 97: "opacity:0;transform:none", 100: "opacity:0;transform:translateY(-46px)"}, L, -8)
        x, y, r = X(u), Y(v), 3.2 + 3.4 * u
        d.add(f'<circle class="{c}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" ' + (f'fill="{col}"/>' if col != GREY else f'fill="{BLACK}" stroke="{BONE}" stroke-width="1.6"/>'))
    # the probe: one payment gets riskier, the answer changes
    path = [(.30, .08), (.30, .08), (.62, .33), (.62, .33), (.80, .80), (.80, .80), (.30, .08)]
    ts = [0, 14, 30, 48, 62, 84, 100]
    kx = d.key({t: f"transform:translateX({X(u) - X(.3):.1f}px)" for t, (u, v) in zip(ts, path)}, L, -8)
    ky = d.key({t: f"transform:translateY({Y(v) - Y(.08):.1f}px)" for t, (u, v) in zip(ts, path)}, L, -8)
    px, py = X(.3), Y(.08)
    d.add(f'<path class="{kx}" d="M{px:.1f} {y0}V{y0 + H}" stroke="{BONE}" stroke-opacity=".55" stroke-width="1.5"/><path class="{ky}" d="M{x0} {py:.1f}H{x0 + W}" stroke="{BONE}" stroke-opacity=".55" stroke-width="1.5"/>',
          f'<g class="{kx}"><g class="{ky}"><circle cx="{px:.1f}" cy="{py:.1f}" r="15" fill="none" stroke="{BONE}" stroke-width="3"/></g></g>')
    for (w1, col, tt) in (("Approve", BONE, (0, 18, 96)), ("Review", BONE, (24, 50, None)), ("Decline", RED, (56, 90, None))):
        a, z, w = tt
        if w:
            k = {0: "opacity:1", z: "opacity:1", z + 3: "opacity:0", w - 1: "opacity:0", 100: "opacity:1"}
        else:
            k = {0: "opacity:0", a: "opacity:0", a + 3: "opacity:1", z: "opacity:1", z + 3: "opacity:0", 100: "opacity:0"}
        c = d.key(k, L, -8, "linear")
        d.add(f'<g class="{c}"{"" if w1 == "Review" else " opacity=%s0%s" % (chr(34), chr(34))}>{d.text(x0, 400, w1, 44, col, 740, 108, ls=-.02)}</g>')
    d.add(d.text(x0 + W, 372, "amount", 20, GREY, 440, anchor="end"), d.text(x0 + W - 12, y0 + 28, "chance of fraud", 20, GREY, 440, anchor="end"))


def s_ops(d):
    """Stock runs down, the forecast fans out, the order lands before the shelf is empty."""
    L = 14
    x0, y0, W, H = 10, 20, 540, 320
    rnd = random.Random(8)
    pts, day, s = [], [], 1.0
    for i in range(37):
        pts.append((i / 60, s))
        sold = .0148 + .008 * math.sin(i * .9) + rnd.random() * .005
        day.append(sold)
        s -= sold
    X, Y = (lambda u: x0 + u * W), (lambda v: y0 + H - v * H * .92)
    now = pts[-1]
    for i in range(1, 5):
        d.add(f'<path d="M{x0} {Y(i / 4):.1f}H{x0 + W}" stroke="{LINE}" stroke-width="1"/>')
    d.add(f'<path d="M{x0} {Y(0):.1f}H{x0 + W}" stroke="{DIM}" stroke-width="1.5"/>')
    k = lambda lo, hi: {0: "opacity:0", lo: "opacity:0", hi: "opacity:1", 95: "opacity:1", 98: "opacity:0", 100: "opacity:0"}

    def draw(p, col, sw, t0, t1, dash=None):
        ln = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        c = d.key({0: f"stroke-dashoffset:{ln:.0f};opacity:1", t0: f"stroke-dashoffset:{ln:.0f};opacity:1", t1: "stroke-dashoffset:0;opacity:1", 95: "stroke-dashoffset:0;opacity:1", 98: "stroke-dashoffset:0;opacity:0", 100: f"stroke-dashoffset:{ln:.0f};opacity:0"}, L, -7, "linear")
        d.add(f'<path class="{c}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-dasharray="{ln:.0f}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in p) + '"/>')
    for i, v in enumerate(day):
        t = 2 + 20 * i / 37
        c = d.key({0: "transform:scaleY(0);opacity:1", round(t, 1): "transform:scaleY(0);opacity:1", round(t + 4, 1): "transform:none;opacity:1", 94: "transform:none;opacity:1", 98: "transform:none;opacity:0", 100: "transform:scaleY(0);opacity:0"}, L, -7, origin=(0, Y(0)))
        d.add(f'<rect class="{c}" x="{X(i / 60) + 1:.1f}" y="{Y(0) - v * 3300:.1f}" width="6" height="{v * 3300:.1f}" fill="{DIM}"/>')
    # forecast fan
    end = .40
    for i, (lo, hi) in enumerate([(.98, .0), (.80, .035), (.62, .07)]):
        c = d.key(k(24 + i * 2, 29 + i * 2), L, -7, "linear")
        u2 = now[0] + end
        a, b = max(0, now[1] - .40 * lo - .06), max(0, now[1] - hi * 1.2 - .06)
        d.add(f'<path class="{c}" fill="{RED}" fill-opacity=".13" d="M{X(now[0]):.1f} {Y(now[1]):.1f}L{X(u2):.1f} {Y(b):.1f}L{X(u2):.1f} {Y(a):.1f}Z"/>')
    draw([(X(u), Y(v)) for u, v in pts], BONE, 4, 2, 22)
    out = [(X(now[0]), Y(now[1])), (X(.72), Y(.17))]
    draw(out, RED, 3.5, 29, 36)
    rec = [(X(.72), Y(.17)), (X(.72), Y(.86)), (X(.80), Y(.77)), (X(.88), Y(.70)), (X(1), Y(.58))]
    draw(rec, BONE, 4, 48, 64)
    c1, c2, c3 = d.key(k(22, 26), L, -7, "linear"), d.key(k(36, 40), L, -7, "linear"), d.key(k(52, 56), L, -7, "linear")
    d.add(f'<path class="{c1}" d="M{X(now[0]):.1f} {y0}V{Y(0):.1f}" stroke="{BONE}" stroke-width="1.5" stroke-dasharray="2 7"/>',
          f'<g class="{c1}">{d.text(X(now[0]) - 12, y0 + 18, "today", 20, GREY, 440, anchor="end")}</g>',
          f'<g class="{c2}"><circle cx="{X(.72):.1f}" cy="{Y(.17):.1f}" r="8" fill="{RED}"/></g>',
          f'<g class="{c2}">{d.text(x0, 384, "Runs out in 7 days. Reorder 240.", 25, BONE, 600)}</g>',
          f'<g class="{c3}">{d.text(x0 + W, 384, "Approved", 25, RED, 640, anchor="end")}</g>')


PROJECTS = [
    ("ocr", "OCR Pilot", None, "Reads Indian and global paperwork on an ordinary CPU and returns data you can use. Bad photos, Hindi and handwriting included.", "Try it live", s_ocr),
    ("spec", "SpecRAG", None, "Answers 5G standards questions with the exact clause behind every claim. If the specs do not say it, neither does it.", "Open the code", s_spec),
    ("retail", "Retail Loss Prevention", ["Retail Loss", "Prevention"], "Ranks store alerts by the money at risk, and never calls it theft until the till has been checked.", "Open the code", s_retail),
    ("fraud", "Fraud Decisions", ["Fraud", "Decisions"], "Weighs the chance of fraud against the money and the customer, then picks the cheapest safe action.", "Open the code", s_fraud),
    ("ops", "Ops Manager", None, "Forecasts demand for every product and recommends one move. Anything big waits for a person.", "Open the code", s_ops),
]


# career, index, contact -------------------------------------------------------
def career(m):
    rows = [("Kalpit Ltd", "AI Software Engineer", "LLM and RAG systems in production", "Sep 2026, now"),
            ("Infinity Assurance", "Software Engineer, AI and ML", "Document AI and damage detection", "Mar to Jul 2026"),
            ("Atlantis Press", "Published research, co-author", "Crop recommendation with uncertainty", "2026"),
            ("LPU", "B.Tech, Computer Science", "Lovely Professional University", "2022 to 2026")]
    W, p, rh = (600, 28, 172) if m else (1200, 48, 132)
    H = 24 + rh * len(rows) + 20
    d = Doc(W, H, "Career. " + ". ".join(f"{a}: {b}, {t}" for a, b, c, t in rows) + ".", BONE, 12)
    n = len(rows)
    for i, (a, b, c, t) in enumerate(rows):
        y = 24 + i * rh
        col = "#5b574f"
        if i:
            d.add(f'<rect x="{p}" y="{y}" width="{W - 2 * p}" height="1.5" fill="#cdc8bd"/>')
        # a line that travels down the list, one row at a time
        s0, s1 = 100 * i / n, 100 * (i + 1) / n
        fr = {0: "transform:scaleX(0);opacity:1"}
        if i:
            fr[round(s0, 1)] = "transform:scaleX(0);opacity:1"
        fr[round(s0 + 16, 1)] = "transform:none;opacity:1"
        fr[round(s1 - 2, 1)] = "transform:none;opacity:1"
        fr[min(99.9, round(s1 + 1, 1))] = "transform:none;opacity:0"
        fr[100] = "transform:scaleX(0);opacity:0"
        cl = d.key(fr, 12, origin=(p, y))
        d.add(f'<rect class="{cl}" x="{p}" y="{y - 1}" width="{W - 2 * p}" height="4" fill="{RED}" opacity="{1 if i == 0 else 0}"/>')
        size = 50 if m else 58
        by = y + (62 if m else 82)
        # each name opens up while its row is active
        hi = 116
        while width(a, size, wght=760, wdth=hi, ls=-.03) > (W - 2 * p if m else 465):
            hi -= 1
        lo, hi_d = [outline(a, p - 2, by, size, 760, v, ls=-.03) for v in (min(88, hi - 16), hi)]
        ts = [0, i / n, i / n + .07, (i + 1) / n - .04, (i + 1) / n + .03, 1]
        ds = [lo, lo, hi_d, hi_d, lo, lo]
        if i == 0:
            ts, ds = [0, .07, .21, .28, 1], [lo, hi_d, hi_d, lo, lo]
        if i == n - 1:
            ts, ds = [0, i / n, i / n + .07, .96, 1], [lo, lo, hi_d, hi_d, lo]
        d.add(d.morph(ds, BLACK, 12, ts))
        if m:
            d.add(d.text(p, by + 38, b, 26, BLACK, 600), d.text(p, by + 72, t, 24, col, 440))
        else:
            d.add(d.text(560, y + 60, b, 27, BLACK, 640), d.text(560, y + 95, c, 24, col, 440), d.text(W - p, y + 60, t, 25, BLACK, 520, anchor="end"))
    return d


INDEX = [("tagger", "Catalog tagger", "Tags product photos, asks when unsure"), ("sanskrit", "SanskritRAG", "Cited answers from Sanskrit texts"),
         ("sack", "Sack counter", "Counts sacks on camera, checks the dispatch"), ("ems", "Employee management", "Leave, payroll and tickets in one place")]


def index_row(m, i, name, line):
    W, H, p = (600, 124, 28) if m else (1200, 104, 48)
    d = Doc(W, H, f"{name}. {line}.", BLACK, 8)
    d.add(f'<rect x="{p}" y="0" width="{W - 2 * p}" height="1.5" fill="{LINE}"/>')
    c = d.key({0: f"transform:translateX({-W}px)", 45: f"transform:translateX({W}px)", 100: f"transform:translateX({W}px)"}, 8, i * .7, "cubic-bezier(.5,0,.3,1)")
    d.add(f'<clipPath id="c"><rect x="{p}" y="0" width="{W - 2 * p}" height="4"/></clipPath><g clip-path="url(#c)"><rect class="{c}" x="{p}" y="0" width="{W * .4:.0f}" height="3" fill="{RED}" transform="translate({-W} 0)"/></g>')
    s = 36 if m else 38
    y = 54 if m else 66
    lo, hi = [outline(name, p - 1, y, s, 720, v, ls=-.02) for v in (88, 112)]
    o = i * .06
    d.add(d.morph([lo, lo, hi, hi, lo, lo], BONE, 8, [0, .06 + o, .22 + o, .46 + o, .6 + o, 1]))
    d.add(d.text(p, 94, line, 24, GREY, 440) if m else d.text(560, y - 2, line, 25, GREY, 440))
    a = d.key({0: "transform:none", 8 + i * 6: "transform:none", 20 + i * 6: "transform:translate(9px,-9px)", 34 + i * 6: "transform:none", 100: "transform:none"}, 8)
    d.add(f'<g class="{a}">{arrow(W - p - 32, y - 2, 20, RED, 3.5)}</g>')
    return d


def contact(m, i, name):
    """One of three doors, set side by side."""
    d = Doc(400, 170, name, RED, 9)
    s, mw = 60, 330
    hi = 118
    while width(name, s, wght=780, wdth=hi, ls=-.03) > mw:
        hi -= 1
    lo, up = [outline(name, 28, 108, s, 780, v, ls=-.03) for v in (74, hi)]
    ts = [0, .02 + i * .3, .14 + i * .3, .26 + i * .3, .38 + i * .3, 1]
    d.add(d.morph([lo, lo, up, up, lo, lo], BLACK, 9, ts))
    if i:
        d.add(f'<rect x="0" y="0" width="2" height="170" fill="{BLACK}" fill-opacity=".25"/>')
    return d


def main():
    for m in (False, True):
        x = "-m" if m else ""
        hero(m).save("name" + x)
        for key, name, lines, line, cta, scene in PROJECTS:
            strip(m, name, line, cta, scene, f"{name}. {line}", lines, key in ("spec", "fraud")).save(key + x)
        career(m).save("career" + x)
        for i, (k, n, l) in enumerate(INDEX):
            index_row(m, i, n, l).save(f"i-{k}{x}")
    for i, n in enumerate(["Portfolio", "LinkedIn", "Email"]):
        contact(False, i, n).save("c-" + n.lower())
    save_glyphs(Path(__file__).parent / "glyphs.json")


if __name__ == "__main__":
    sys.exit(main())
