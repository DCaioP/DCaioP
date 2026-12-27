#!/usr/bin/env python3
"""Freeze font outlines into data/glyphs.json, so every other script is stdlib only.

An SVG shown through <img> cannot load a web font, and a system font changes per visitor.
Text is therefore drawn as paths. Run this only to add characters or change a font:

    uv run --with fonttools scripts/fetch_glyphs.py <FiraCode-Bold.ttf> <FiraCode-Medium.ttf> <GochiHand-Regular.ttf>

Fira Code and Gochi Hand are both under the SIL Open Font License.
"""
import json
import re
import string
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

CHARS = string.ascii_letters + string.digits + string.punctuation + " ·âãáéíóúçÇ"
OUT = Path(__file__).parent / "data" / "glyphs.json"


def outlines(path):
    font = TTFont(path)
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    k = 1000 / font["head"].unitsPerEm
    face = {}
    for ch in CHARS:
        name = cmap.get(ord(ch))
        if not name:
            continue
        pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
        # font space is y up, SVG is y down
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, 0, 0)))
        face[ch] = [round(glyphs[name].width * k), re.sub(r"\s+", " ", pen.getCommands())]
    return face


if __name__ == "__main__":
    bold, medium, hand = sys.argv[1:4]
    OUT.write_text(json.dumps(
        {"bold": outlines(bold), "medium": outlines(medium), "hand": outlines(hand)},
        ensure_ascii=False, separators=(",", ":")))
    print(OUT, OUT.stat().st_size // 1024, "KB")
