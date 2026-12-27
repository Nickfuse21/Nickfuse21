"""Writes glyphs.json: Mona Sans, GitHub's own typeface, and Doto for
the station board, as outlines for graph.py.

    pip install fonttools
    python .github/scripts/draw.py MonaSans.ttf Doto.ttf

Needed again only if a new weight or character is wanted.
"""
import json
import sys
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

CUTS = {"4": dict(wght=420, wdth=100), "6": dict(wght=620, wdth=104), "led": dict(wght=900, ROND=0)}
CHARS = [chr(c) for c in range(32, 127)] + list("₹–·’é")


class Pen(BasePen):
    def __init__(self, glyphs, k):
        super().__init__(glyphs)
        self.out, self.k = [], k

    def put(self, op, *pts):
        self.out.append(op + " ".join(f"{round(x * self.k)} {round(-y * self.k)}" for x, y in pts))

    def _moveTo(self, p):
        self.put("M", p)

    def _lineTo(self, p):
        self.put("L", p)

    def _curveToOne(self, a, b, c):
        self.put("C", a, b, c)

    def _qCurveToOne(self, a, b):
        self.put("Q", a, b)

    def _closePath(self):
        self.out.append("Z")


out = {}
for name, axes in CUTS.items():
    font = TTFont(sys.argv[2 if name == "led" else 1])
    axes |= {a.axisTag: a.defaultValue for a in font["fvar"].axes if a.axisTag not in axes}
    font = instantiateVariableFont(font, axes)
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), 1000 / font["head"].unitsPerEm
    out[name] = {}
    for ch in CHARS:
        if ord(ch) in cmap:
            pen = Pen(glyphs, k)
            glyphs[cmap[ord(ch)]].draw(pen)
            out[name][ch] = [round(glyphs[cmap[ord(ch)]].width * k), "".join(pen.out)]
Path(__file__).with_name("glyphs.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
