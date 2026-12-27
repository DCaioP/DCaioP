"""Shared pieces for the profile's SVGs: palette, squircle, outlined text, animation, flame.

Everything here is stdlib only, because activity_graph.py runs it inside the GitHub Action.

Animation is SMIL, not CSS: an SVG inside <img> has no script, and Safari does not animate path data
or clip shapes from CSS. SMIL ignores prefers-reduced-motion, so svg() draws each piece twice, moving
and at rest, and a media query picks one.
"""
import json
import math
import re
from pathlib import Path

DATA = Path(__file__).parent / "data"
GLYPHS = json.loads((DATA / "glyphs.json").read_text())

BG, PANEL, LINE, RULE = "#0D1117", "#0F141B", "#30363D", "#1E2630"
TEXT, MUTED = "#E6EDF3", "#8B949E"
RED, RED_DARK, RED_LIGHT = "#FF2E2E", "#B01217", "#FF6B6B"
ORANGE, GOLD, CREAM = "#FF7A1A", "#FFC83D", "#FFF1C2"

_still = False
_shared = {}  # long outlines already in the document, so the resting drawing can point at them


def n(v, digits=2):
    """Shortest decimal for a coordinate."""
    s = f"{v:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def uid(name):
    """The moving and the resting drawing share one document, so their ids cannot collide."""
    return name + ("-s" if _still else "")


# ---------------------------------------------------------------- document

def svg(w, h, draw, label, box=None):
    global _still
    _still = False
    _shared.clear()
    moving = draw()
    _still = True
    resting = draw()
    _still = False
    x, y, bw, bh = box or (0, 0, w, h)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(w)}" height="{n(h)}" '
        f'viewBox="{n(x)} {n(y)} {n(bw)} {n(bh)}" role="img" aria-label="{esc(label)}">'
        f"<title>{esc(label)}</title>"
        "<style>.s{display:none}@media(prefers-reduced-motion:reduce){.m{display:none}.s{display:inline}}</style>"
        f'<g class="m">{moving}</g><g class="s">{resting}</g></svg>\n'
    )


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def g(content, **attrs):
    return f"<g{_attrs(attrs)}>{content}</g>"


def path(d, inner="", **attrs):
    return f'<path d="{d}"{_attrs(attrs)}>{inner}</path>' if inner else f'<path d="{d}"{_attrs(attrs)}/>'


def _attrs(attrs):
    return "".join(f' {k.rstrip("_").replace("_", "-")}="{n(v) if isinstance(v, float) else v}"'
                   for k, v in attrs.items() if v is not None)


# ---------------------------------------------------------------- shapes

def squircle(x, y, w, h, r, smooth=0.8):
    """Rounded rect with continuous curvature (Figma's corner smoothing): the edge eases into
    the corner instead of switching from straight to arc."""
    p = min((1 + smooth) * r, w / 2, h / 2)
    r = min(r, w / 2, h / 2)
    smooth = min(smooth, p / r - 1)
    arc = 90 * (1 - smooth)
    s = math.sin(math.radians(arc / 2)) * r * math.sqrt(2)
    c = r * math.tan(math.radians((90 - arc) / 4)) * math.cos(math.radians(45 * smooth))
    d = c * math.tan(math.radians(45 * smooth))
    b = (p - s - c - d) / 3
    a = 2 * b
    out = [f"M{n(x + w - p)} {n(y)}"]
    # the same corner, turned 90 degrees each time
    for (ux, uy), (vx, vy), end in (
        ((1, 0), (0, 1), (x + w, y + h - p)),
        ((0, 1), (-1, 0), (x + p, y + h)),
        ((-1, 0), (0, -1), (x, y + p)),
        ((0, -1), (1, 0), None),
    ):
        q = lambda i, j: f"{n(ux * i + vx * j)} {n(uy * i + vy * j)}"
        out.append(f"c{q(a, 0)} {q(a + b, 0)} {q(a + b + c, d)}")
        out.append(f"a{n(r)} {n(r)} 0 0 1 {q(s, s)}")
        out.append(f"c{q(d, c)} {q(d, b + c)} {q(d, a + b + c)}")
        if end:
            out.append(f"L{n(end[0])} {n(end[1])}")
    return "".join(out) + "Z"


def width(s, size, face="bold"):
    return sum(GLYPHS[face][ch][0] for ch in s) * size / 1000


def text(s, x, y, size, face="bold", anchor="start", **attrs):
    """Text as one path, baseline at y."""
    x -= width(s, size, face) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
    k, out = size / 1000, []
    for ch in s:
        adv, d = GLYPHS[face][ch]
        for cmd, nums in re.findall(r"([A-Z])([^A-Z]*)", d):
            v = [float(t) for t in re.findall(r"-?[\d.]+", nums)]
            if cmd == "H":
                pts = [x + v[0] * k]
            elif cmd == "V":
                pts = [y + v[0] * k]
            else:
                pts = [(x if i % 2 == 0 else y) + t * k for i, t in enumerate(v)]
            out.append(cmd + " ".join(n(t, 1 if size > 20 else 2) for t in pts))
        x += adv * k
    drawn = path("".join(out), **attrs)
    if drawn in _shared:
        return f'<use href="#{_shared[drawn]}"/>'
    _shared[drawn] = f"t{len(_shared)}"
    return path("".join(out), id=_shared[drawn], **attrs)


# ---------------------------------------------------------------- animation

EASE = {"io": ".65 0 .35 1", "out": ".16 1 .3 1", "in": ".7 0 .84 0", "lin": "0 0 1 1"}


def anim(attr, keys, dur, kind=None, step=False, begin=0):
    """Looping keyframes. With kind, attr names the transform (gradientTransform for a gradient). keys = [(second, value[, ease into it])], held before the first and after the last."""
    if _still:
        return ""
    keys = [(k + ("io",))[:3] for k in keys]
    if keys[0][0] > 0:
        keys.insert(0, (0, keys[0][1], "lin"))
    if keys[-1][0] < dur and not step:
        keys.append((dur, keys[-1][1], "lin"))
    val = lambda v: v if isinstance(v, str) else " ".join(n(t) for t in v) if isinstance(v, tuple) else n(v)
    times = ";".join(f"{t / dur:.4f}".rstrip("0").rstrip(".") or "0" for t, _, _ in keys)
    values = ";".join(val(v) for _, v, _ in keys)
    # SMIL splines cannot leave 0..1: an overshoot needs its own key, see pop()
    mode = 'calcMode="discrete"' if step else (
        'calcMode="spline" keySplines="' + ";".join(EASE[e] for _, _, e in keys[1:]) + '"')
    tag = f'animateTransform attributeName="{attr or "transform"}" type="{kind}"' if kind else f'animate attributeName="{attr}"'
    late = f' begin="{n(begin)}s"' if begin else ""
    return f'<{tag} dur="{n(dur)}s" repeatCount="indefinite"{late} {mode} keyTimes="{times}" values="{values}"/>'


def move(content, keys, dur, rest="0 0", **kw):
    return f'<g transform="translate({rest})">{anim(None, keys, dur, "translate", **kw)}{content}</g>'


def turn(content, keys, dur, cx=0, cy=0, rest=0, **kw):
    """Rotate about (cx, cy)."""
    keys = [(k[0], (k[1], cx, cy)) + tuple(k[2:]) for k in keys]
    return f'<g transform="rotate({n(rest)} {n(cx)} {n(cy)})">{anim(None, keys, dur, "rotate", **kw)}{content}</g>'


def scale(content, keys, dur, cx=0, cy=0, rest="1", **kw):
    """Scale about (cx, cy)."""
    return (f'<g transform="translate({n(cx)} {n(cy)})"><g transform="scale({rest})">{anim(None, keys, dur, "scale", **kw)}'
            f'<g transform="translate({n(-cx)} {n(-cy)})">{content}</g></g></g>')


def fade(content, keys, dur, rest=1, **kw):
    return f'<g opacity="{n(rest)}">{anim("opacity", keys, dur, **kw)}{content}</g>'


def pop(at, until, dur, peak=1.18):
    """Scale keys: nothing, a quick overshoot at `at`, gone at `until`."""
    return [(0, 0), (at, 0, "lin"), (at + 0.16, peak, "out"), (at + 0.34, 1), (until, 1, "lin"),
            (min(dur, until + 0.18), 0, "in")]


def ink(d, t0, t1, dur, color=RED, w=2.6, ease="io", **attrs):
    """A stroke drawn from t0 to t1. The offset starts past 1 so the round cap leaves no dot behind."""
    return path(d, anim("stroke-dashoffset", [(0, 1.1), (t0, 1.1, "lin"), (t1, 0, ease)], dur), fill="none",
                stroke=color, stroke_width=w, stroke_linecap="round", stroke_linejoin="round",
                pathLength=1, stroke_dasharray="1 2", **attrs)


# ---------------------------------------------------------------- flame

# Contours in a 64 box, as cubic control points: start, then triples. The tips are the sharp joints.
_OUTER = [(32, 62), (17, 62), (8, 51), (8, 39), (8, 29), (16, 25), (15, 12), (22, 16), (25, 21), (25, 27),
          (27, 18), (28, 9), (37, 1), (36, 13), (43, 17), (45, 26), (48, 23), (49, 19), (48, 14),
          (54, 21), (56, 31), (56, 39), (56, 51), (47, 62), (32, 62)]
_MIDDLE = [(32, 62), (21, 62), (15, 54), (15, 45), (15, 37), (21, 34), (21, 25), (26, 28), (28, 32), (28, 36),
           (30, 29), (31, 23), (36, 17), (36, 26), (41, 29), (43, 36), (45, 34), (45, 32), (45, 29),
           (48, 34), (49, 39), (49, 45), (49, 54), (43, 62), (32, 62)]
_CORE = [(32, 62), (25, 62), (22, 57), (22, 51), (22, 43), (31, 41), (32, 31), (36, 38), (42, 43), (42, 51),
         (42, 57), (39, 62), (32, 62)]


def _contour(points, p, sway, lick):
    """One pose of the flame at phase p (0..1). A wave travels from base to tip, so the base stays put
    and the tongues whip; whole-number harmonics keep the loop seamless."""
    out = []
    for x, y in points:
        h = max(0, (62 - y) / 61)
        dx = sway * h ** 1.4 * (math.sin(2 * math.pi * (p - 1.1 * h)) + 0.45 * math.sin(2 * math.pi * (2 * p - 1.7 * h) + x / 9))
        dy = lick * h ** 1.6 * math.sin(2 * math.pi * (p + x / 37) + 0.8)
        out.append((x + dx, y + dy))
    d = f"M{n(out[0][0])} {n(out[0][1])}"
    for i in range(1, len(out), 3):
        d += "C" + " ".join(f"{n(a)} {n(b)}" for a, b in out[i:i + 3])
    return d + "Z"


def flame(dur=1.2, poses=14, sparks=True):
    """The commit fire, in a 64 box standing on y = 62."""
    out = []
    layers = [(_OUTER, RED, 6.2, 5.2, 0), (_MIDDLE, ORANGE, 4.6, 4.2, 0.12), (_CORE, GOLD, 3.0, 3.4, 0.26)]
    for points, color, sway, lick, lag in layers:
        frames = [_contour(points, (i / poses - lag) % 1, sway, lick) for i in range(poses + 1)]
        keys = [(dur * i / poses, d, "lin") for i, d in enumerate(frames)]
        out.append(path(frames[3], anim("d", keys, dur), fill=color))
    if sparks:
        for x, y, r, span, late, color in ((20, 14, 1.7, 1.8, 0, ORANGE), (45, 12, 1.4, 1.5, 0.7, GOLD), (31, 6, 1.2, 2.1, 1.2, RED)):
            dot = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
            out.append(fade(move(dot, [(0, (0, 16)), (span, (5 if x < 32 else -5, -12), "out")], span, begin=late),
                            [(0, 0), (span * 0.25, 1), (span, 0)], span, rest=0, begin=late))
    return "".join(out)
