"""Drawing kit for the profile graphics.

All type is set with HarfBuzz and written as outlines, so every viewer sees the
same letters. Titles move along Archivo's width axis: the outlines of each step
are computed here and the SVG only interpolates between them.
"""
import io
import re
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
BLACK, BONE, RED = "#0b0b0b", "#efece6", "#ff4a1c"
GREY, LINE, DIM = "#a19d96", "#2c2b29", "#5d5a55"
PAPER = {BLACK: BONE, BONE: BLACK, GREY: "#625d54", LINE: "#d2ccc0", DIM: "#9b9589", "#1d1c1a": "#dfd9cd", RED: "#e03c0f"}


def _load(path):
    f = TTFont(path)
    f.flavor = None
    b = io.BytesIO()
    f.save(b)
    return TTFont(io.BytesIO(b.getvalue())), hb.Face(b.getvalue())


FONTS = {"a": _load(ROOT / "docs/fonts/archivo.woff2"),
         "d": _load(Path(__file__).parent / "fonts/anek-devanagari.woff2")}
CAP = 0.686


class _Pen(BasePen):
    """Absolute M/L/Q/C only, so two steps of one glyph always have the same commands."""

    def __init__(self, gs, f):
        super().__init__(gs)
        self.o, self.f = [], f

    def _p(self, *pts):
        return " ".join("{:g} {:g}".format(*(round(v, 1) for v in self.f(*p))) for p in pts)

    def _moveTo(self, p):
        self.o.append("M" + self._p(p))

    def _lineTo(self, p):
        self.o.append("L" + self._p(p))

    def _qCurveToOne(self, a, b):
        self.o.append("Q" + self._p(a, b))

    def _curveToOne(self, a, b, c):
        self.o.append("C" + self._p(a, b, c))

    def _closePath(self):
        self.o.append("Z")


_gs, _hb = {}, {}


def _inst(font, wght, wdth):
    k = (font, round(wght), round(wdth, 2))
    if k not in _gs:
        tt, face = FONTS[font]
        axes = {a.axisTag for a in tt["fvar"].axes}
        loc = {t: v for t, v in (("wght", wght), ("wdth", wdth)) if t in axes}
        _gs[k] = tt.getGlyphSet(location=loc)
        f = hb.Font(face)
        f.set_variations(loc)
        _hb[k] = f
    return _gs[k], _hb[k], FONTS[font][0].getGlyphOrder()


CMAP = {k: v[0].getBestCmap() for k, v in FONTS.items()}


def runs(s, font):
    """Split a line where the font has no letter for it (Latin digits in Hindi, the rupee sign)."""
    out = []
    for ch in s:
        f = out[-1][0] if ch == " " and out else font if ord(ch) in CMAP[font] else next((k for k in CMAP if ord(ch) in CMAP[k]), font)
        if out and out[-1][0] == f:
            out[-1][1] += ch
        else:
            out.append([f, ch])
    return out


def shape(s, wght=500, wdth=100, font="a", ls=0.0):
    """(font, glyph, x, y) for each glyph and the advance width, per 1 em = 1000 units."""
    out, x = [], 0
    for f, part in runs(s, font):
        gl, adv = _shape(part, wght, wdth, f, ls)
        out += [(f, g, x + a, b) for g, (a, b) in ((g, (a, b)) for g, a, b in gl)]
        x += adv + ls * 1000
    return out, x - ls * 1000


def _shape(s, wght, wdth, font, ls):
    gs, f, order = _inst(font, wght, wdth)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(f, buf, {"kern": True, "liga": True})
    k = 1000 / FONTS[font][0]["head"].unitsPerEm
    x, out = 0, []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((order[i.codepoint], x + p.x_offset * k, p.y_offset * k))
        x += p.x_advance * k + ls * 1000
    return out, x - ls * 1000


def width(s, size, **kw):
    return shape(s, **kw)[1] * size / 1000


def outline(s, x, y, size, wght=500, wdth=100, font="a", ls=0.0, warp=None):
    """One path string for a line of text, optionally bent by warp(x, y)."""
    d = []
    for fo, g, gx, gy in shape(s, wght, wdth, font, ls)[0]:
        gs = _inst(fo, wght, wdth)[0]
        u = FONTS[fo][0]["head"].unitsPerEm

        def f(px, py, gx=gx, gy=gy, u=u):
            q = (x + (gx + px * 1000 / u) * size / 1000, y - (gy + py * 1000 / u) * size / 1000)
            return warp(*q) if warp else q
        pen = _Pen(gs, f)
        gs[g].draw(pen)
        d += pen.o
    return "".join(d)


class Doc:
    def __init__(self, w, h, label, bg=BLACK, loop=12):
        self.w, self.h, self.label, self.bg, self.loop = w, h, label, bg, loop
        self.body, self.css, self.defs, self.n = [], [], {}, 0

    def add(self, *s):
        self.body += s
        return self

    # type -----------------------------------------------------------------
    def text(self, x, y, s, size, fill=BONE, wght=500, wdth=100, anchor="start", font="a", ls=0.0, cls="", extra=""):
        gl, adv = shape(s, wght, wdth, font, ls)
        k = size / 1000
        x -= adv * k * {"start": 0, "middle": .5, "end": 1}[anchor]
        out = []
        for fo, g, gx, gy in gl:
            gs = _inst(fo, wght, wdth)[0]
            u = 1000 / FONTS[fo][0]["head"].unitsPerEm
            key = (fo, round(wght), round(wdth, 2), g)
            if key not in self.defs:
                pen = _Pen(gs, lambda a, b: (round(a * u), round(-b * u)))
                gs[g].draw(pen)
                self.defs[key] = (f"g{len(self.defs)}", "".join(pen.o))
            i, d = self.defs[key]
            if d:
                out.append(f'<use href="#{i}" x="{gx:.0f}"' + (f' y="{-gy:.0f}"' if gy else "") + "/>")
        c = f' class="{cls}"' if cls else ""
        return f'<g{c}{extra}><g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.4f})">{"".join(out)}</g></g>'

    def para(self, x, y, s, size, maxw, lead=1.36, **kw):
        m = {k: v for k, v in kw.items() if k in ("wght", "wdth", "font", "ls")}
        lines, cur = [], ""
        for w in s.split():
            t = (cur + " " + w).strip()
            if cur and width(t, size, **m) > maxw:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
        return "".join(self.text(x, y + i * size * lead, l, size, **kw) for i, l in enumerate(lines)), y + (len(lines) - 1) * size * lead

    # motion ---------------------------------------------------------------
    def key(self, frames, dur=None, delay=0, ease="cubic-bezier(.6,0,.2,1)", origin=None):
        """Loop a set of {percent: css} and return the class that plays it."""
        self.n += 1
        c = f"k{self.n}"
        fr = "".join(f"{p}%{{{v}}}" for p, v in frames.items())
        o = f"transform-box:view-box;transform-origin:{origin[0]:.1f}px {origin[1]:.1f}px;" if origin else ""
        self.css.append(f"@keyframes {c}{{{fr}}}.{c}{{{o}animation:{c} {dur or self.loop}s {ease} {delay:.2f}s infinite both}}")
        return c

    def morph(self, ds, fill, dur, times=None, cls=""):
        ds = list(ds)
        assert len({''.join(ch for ch in d if ch.isalpha()) for d in ds}) == 1, "steps must share commands"
        n = len(ds)
        t = times or [i / (n - 1) for i in range(n)]
        sp = ";".join([".65 0 .2 1"] * (n - 1))
        return (f'<path fill="{fill}" d="{ds[0]}"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" calcMode="spline" '
                f'keyTimes="{";".join(f"{v:.3f}".rstrip("0").rstrip(".") for v in t)}" keySplines="{sp}" values="{";".join(ds)}"/></path>')

    def title(self, x, y, s, size, fill=BONE, maxw=None, wght=760, lo=84, hi=118, dur=None):
        """A project name that slowly opens and closes along the width axis."""
        if maxw:
            while width(s, size, wght=wght, wdth=hi, ls=-.03) > maxw:
                hi -= 1
            lo = min(lo, hi - 24)
        steps = [hi, hi, lo, lo, hi]
        return self.morph([outline(s, x, y, size, wght, w, ls=-.03) for w in steps], fill, dur or self.loop, [0, .36, .52, .84, 1])

    def svg(self):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.defs.values() if d)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.label, quote=True)}">'
                f'<title>{escape(self.label)}</title><style>{"".join(self.css)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
                f'<defs>{defs}</defs><rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>{"".join(self.body)}</svg>\n')

    def on_paper(self):
        """The same drawing on the light ground."""
        self.paper = True
        return self

    def save(self, name):
        p = ROOT / "assets" / "p" / f"{name}.svg"
        p.parent.mkdir(exist_ok=True)
        out = self.svg()
        if getattr(self, "paper", False):
            for a, b in PAPER.items():
                out = out.replace(a, "@" + b[1:])
            out = re.sub(r"@([0-9a-f]{6})", r"#\1", out)
        p.write_text(out, encoding="utf-8")
        print(f"{name}: {p.stat().st_size / 1024:.0f} KB")


def save_glyphs(path):
    """Outlines for live.py, which runs in Actions without any font tools."""
    import json
    chars = "".join(map(chr, range(32, 127))) + "’‘“”–…·é"
    out = {}
    for wght, wdth in ((760, 118), (640, 100), (440, 100)):
        gs = _inst("a", wght, wdth)[0]
        t = {}
        for ch in chars:
            gl, adv = shape(ch, wght, wdth)
            pen = _Pen(gs, lambda a, b: (round(a), round(-b)))
            gs[gl[0][1]].draw(pen)
            t[ch] = [round(adv), "".join(pen.o)]
        out[str(wght)] = t
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
