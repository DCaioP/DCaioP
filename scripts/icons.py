"""Animated section and project icons, each drawn in a 64 box."""
import json
import math

from kit import (BG, CREAM, DATA, GOLD, MUTED, ORANGE, RED, RED_DARK, RED_LIGHT, anim, fade, flame, g, ink, move, n,
                 path, scale, squircle, turn, uid)

MARKS = json.loads((DATA / "icons.json").read_text())
PAPER, PAPER_SHADE, INK = "#F6F1E7", "#D9D0BF", "#8A94A3"
STEEL, STEEL_DARK = "#C3CDD8", "#7F8C9A"


def rect(x, y, w, h, r, **attrs):
    return path(squircle(x, y, w, h, r), **attrs)


def stroke(d, inner="", color=RED, w=2.6, **attrs):
    return path(d, inner, fill="none", stroke=color, stroke_width=w, stroke_linecap="round",
                stroke_linejoin="round", **attrs)


def star(cx, cy, r, inner=0.36, points=4, spin=0):
    out = []
    for i in range(points * 2):
        a = math.pi * i / points + math.radians(spin) - math.pi / 2
        k = r if i % 2 == 0 else r * inner
        out.append(f"{n(cx + k * math.cos(a))} {n(cy + k * math.sin(a))}")
    return "M" + "L".join(out) + "Z"


def pencil(size=1.0):
    """Tip at the origin, leaning right."""
    k = lambda *p: "M" + "L".join(f"{n(x * size)} {n(y * size)}" for x, y in p) + "Z"
    body = (path(k((-3.2, -8), (3.2, -8), (3.2, -26), (-3.2, -26)), fill=GOLD)
            + path(k((0.6, -8), (3.2, -8), (3.2, -26), (0.6, -26)), fill=ORANGE)
            + path(k((-3.2, -26), (3.2, -26), (3.2, -28.5), (-3.2, -28.5)), fill=STEEL)
            + path(k((-3.2, -28.5), (3.2, -28.5), (3.2, -32), (-3.2, -32)), fill=RED)
            + path(k((0, 0), (3.2, -8), (-3.2, -8)), fill=CREAM)
            + path(k((0, 0), (1.3, -3.2), (-1.3, -3.2)), fill="#2B2F36"))
    return f'<g transform="rotate(38)">{body}</g>'


def notebook():
    """Writes three lines, turns the page, starts again."""
    dur = 5.2
    left = "M32 19C26 14 16 13 7 15V51C16 49 26 50 32 55Z"
    right = "M32 19C38 14 48 13 57 15V51C48 49 38 50 32 55Z"
    cover = "M32 23C26 18 14 17 3 19V56C15 54 26 55 32 60C38 55 49 54 61 56V19C50 17 38 18 32 23Z"
    rows = [25, 33, 41]
    old = "".join(stroke(f"M27 {y + 1.5}C22 {y - 1.5} 17 {y - 2} 12 {y - 1.5}", color=INK, w=2.2) for y in rows)
    lines, track = "", []
    for i, y in enumerate(rows):
        t0, end = 0.25 + i * 0.85, (52, 47, 50)[i]
        d = f"M37 {y + 1.5}C42 {y - 1.5} {end - 5} {y - 2} {end} {y - 1.5}"
        lines += ink(d, t0, t0 + 0.6, dur)
        track += [(t0, (37, y + 1.5)), (t0 + 0.3, (43, y - 0.8), "lin"), (t0 + 0.6, (end, y - 1.5), "lin")]
    track = [(0, (37, 26.5))] + track + [(3.0, (54, 22)), (4.8, (54, 22)), (dur, (37, 26.5))]
    flip = 3.2
    half = flip + 0.45
    page = (path(right, fill=PAPER) + fade(lines, [(0, 1), (half, 0), (dur, 0)], dur, step=True)
            + (fade(f'<g transform="translate(64 0) scale(-1 1)">{old}</g>', [(0, 0), (half, 1)], dur, rest=0, step=True)))
    turning = scale(page, [(0, (1, 1)), (flip, (1, 1), "lin"), (half, (0.02, 1.06), "in"), (half + 0.02, (-0.02, 1.06), "lin"),
                           (flip + 0.95, (-1, 1), "out"), (dur, (-1, 1), "lin")], dur, cx=32)
    return (path(cover, fill=RED) + path("M32 23V60C26 55 15 54 3 56V19C14 17 26 18 32 23Z", fill=RED_DARK)
            + path(left, fill=PAPER_SHADE) + old + path(right, fill=PAPER) + turning
            + stroke("M32 19V55", color=INK, w=1.2, opacity=0.6)
            + move(pencil(0.95), track, dur, rest="50 39.5"))


def fire():
    return flame()


def _sword():
    """Point up, crossing at the origin."""
    return (path("M0 -33L4 -27V13H0Z", fill=STEEL_DARK) + path("M0 -33L-4 -27V13H0Z", fill=STEEL)
            + rect(-10, 12, 20, 5, 2.4, fill=RED) + path("M-2.6 17H2.6V26H-2.6Z", fill=RED_DARK)
            + f'<circle cy="28" r="3.6" fill="{GOLD}"/>')


def swords():
    """Wind up, clash, ring, settle."""
    dur, hit, out = 3.0, 1.05, ""
    for side in (-1, 1):
        keys = [(0, 45 * side), (0.35, 45 * side, "lin"), (0.85, 72 * side), (hit, 39 * side, "in"),
                (hit + 0.12, 49 * side, "out"), (hit + 0.26, 43 * side), (hit + 0.42, 45 * side)]
        out += f'<g transform="translate(32 34)">{turn(_sword(), keys, dur, rest=45 * side)}</g>'
    spark = path(star(32, 30, 17), fill=GOLD) + path(star(32, 30, 9), fill="#FFFFFF")
    spark = scale(spark, [(0, 0), (hit - 0.02, 0, "lin"), (hit + 0.1, 1.15, "out"), (hit + 0.45, 0, "in")], dur, 32, 30, rest="0")
    chips = ""
    for a in (-150, -95, -55, -20):
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        dot = f'<circle cx="32" cy="30" r="1.7" fill="{ORANGE}"/>'
        chips += fade(move(dot, [(0, (0, 0)), (hit, (0, 0), "lin"), (hit + 0.6, (26 * dx, 24 * dy + 6), "out")], dur),
                      [(0, 0), (hit, 0, "lin"), (hit + 0.04, 1, "lin"), (hit + 0.6, 0, "in")], dur, rest=0)
    return out + spark + chips


def pin():
    """The pin lifts and drives the note back into the board."""
    dur, hit = 3.2, 1.2
    note = (rect(9, 17, 46, 42, 9, fill=PAPER, stroke=PAPER_SHADE, stroke_width=1.6)
            + "".join(stroke(f"M18 {y}H{x}", color=c, w=3) for y, x, c in ((36, 45, INK), (44, 40, INK), (52, 32, RED))))
    note = turn(note, [(0, -3), (0.5, -3), (hit - 0.1, -9), (hit + 0.12, 2, "out"), (hit + 0.4, -4), (hit + 0.7, -3)], dur, 32, 22, rest=-3)
    head = (path("M31.2 18H32.8L32 29Z", fill=STEEL_DARK) + path("M26 9H38L40 17C36 20 28 20 24 17Z", fill=RED_DARK)
            + f'<ellipse cx="32" cy="8" rx="8.5" ry="4.6" fill="{RED}"/><ellipse cx="29.5" cy="7" rx="3" ry="1.3" fill="{RED_LIGHT}"/>')
    head = move(f'<g transform="rotate(14 32 28)">{head}</g>',
                [(0, (0, 0)), (0.5, (0, 0), "lin"), (hit - 0.18, (5, -7)), (hit, (0, 1.5), "in"), (hit + 0.2, (0, 0))], dur)
    ring = "".join(stroke(f"M{x0} {y0}L{x1} {y1}", color=ORANGE, w=2.4) for x0, y0, x1, y1 in
                   ((18, 14, 12, 9), (47, 15, 53, 11), (19, 27, 13, 29), (45, 28, 51, 31)))
    ring = fade(ring, [(0, 0), (hit, 0, "lin"), (hit + 0.04, 1, "lin"), (hit + 0.45, 0)], dur, rest=0)
    return note + ring + head


def crown():
    dur = 3.4
    body = "M8 20L20 32L32 12L44 32L56 20L51 50H13Z"
    clip = uid("crown")
    gems = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{RED}"/>' for x, y, r in ((8, 17, 4), (32, 9, 4.6), (56, 17, 4)))
    sheen = move(path("M-14 0L-4 0L-16 64L-26 64Z", fill="#FFFFFF", opacity=0.75), [(0, (0, 0)), (1.4, (0, 0), "lin"), (2.3, (92, 0))], dur)
    return (f'<clipPath id="{clip}">{path(body)}</clipPath>' + path(body, fill=GOLD, stroke=GOLD, stroke_width=3, stroke_linejoin="round")
            + path("M32 12L44 32L56 20L51 50H32Z", fill=ORANGE, opacity=0.45) + g(sheen, clip_path=f"url(#{clip})")
            + rect(11, 47, 42, 9, 3, fill=RED) + gems
            + "".join(f'<circle cx="{x}" cy="51.5" r="2" fill="{CREAM}"/>' for x in (20, 32, 44)))


def bolt():
    """Strikes twice, then holds the charge."""
    dur = 3.0
    zig = "M38 3L12 36H28L23 61L52 25H35Z"
    flash = fade(path(zig, fill="#FFFFFF"), [(0, 0), (0.6, 0, "lin"), (0.64, 1, "lin"), (0.76, 0), (0.86, 0.9, "lin"), (1.2, 0)], dur, rest=0)
    arcs = "".join(stroke(d, color=c, w=2.2) for d, c in (
        ("M7 20L12 16L10 25L16 22", RED), ("M55 42L50 46L56 49L49 55", RED), ("M50 6L48 12L55 12L52 18", ORANGE), ("M13 46L18 49L13 54", ORANGE)))
    arcs = fade(arcs, [(0, 0), (0.62, 1), (0.74, 0), (0.86, 1), (1.05, 0), (1.12, 1), (1.3, 0)], dur, rest=0, step=True)
    jolt = [(0, (0, 0)), (0.6, (0, -2.5)), (0.66, (0, 2)), (0.86, (0, -1)), (1.1, (0, 0))]
    return arcs + move(path(zig, fill=GOLD, stroke=GOLD, stroke_width=2, stroke_linejoin="round")
                       + path("M35 25H52L23 61L28 36Z", fill=ORANGE, opacity=0.6) + flash, jolt, dur)


def styles():
    """A desktop window full of liquid."""
    clip, dur = uid("glass"), 3.2

    def wave(y, a, p):
        at = lambda i: y + a * math.sin(2 * math.pi * (p + i / 6))
        d = f"M2 60V{n(at(0))}"
        for i in range(6):
            bend = 2 * at(i + 0.5) - (at(i) + at(i + 1)) / 2
            d += f"Q{7 + i * 10} {n(bend)} {12 + i * 10} {n(at(i + 1))}"
        return d + "V60Z"

    liquid = ""
    for y, a, color, way in ((34, 3.4, RED_DARK, 1), (40, 3, RED, -1), (48, 2.4, RED_LIGHT, 1)):
        keys = [(dur * i / 12, wave(y, a, way * i / 12), "lin") for i in range(13)]
        liquid += path(wave(y, a, 0), anim("d", keys, dur), fill=color)
    dots = "".join(f'<circle cx="{x}" cy="17" r="2.5" fill="{c}"/>' for x, c in ((14, RED), (22, GOLD), (30, MUTED)))
    frame = squircle(4, 8, 56, 48, 13)
    return (f'<clipPath id="{clip}">{path(frame)}</clipPath>' + path(frame, fill="#1B222C") + g(liquid, clip_path=f"url(#{clip})")
            + dots + path(frame, fill="none", stroke=MUTED, stroke_width=2.4))


def branding():
    """The BrainX mark, untouched, with light running over its gold."""
    grad, dur = uid("gold"), 3.6
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in
                    ((0, "#CB9A2E"), (0.38, "#CB9A2E"), (0.5, "#FFF0C0"), (0.62, "#CB9A2E"), (1, "#CB9A2E")))
    sweep = anim("gradientTransform", [(0, (-520, -520)), (0.4, (-520, -520), "lin"), (2.6, (520, 520))], dur, "translate")
    return (f'<linearGradient id="{grad}" gradientUnits="userSpaceOnUse" x1="100" y1="100" x2="600" y2="600">{stops}{sweep}</linearGradient>'
            f'<g transform="translate(-4.6 -4.6) scale(.1046)">{path(MARKS["brainx"]["d"], fill=f"url(#{grad})")}</g>')


def spacefetch():
    """A black hole: the disc streams around, its far side bends over the top."""
    rings = ((29, 8.4, 3.4, RED_DARK, RED, 3.2), (24.6, 6.6, 3.2, RED, ORANGE, 2.4), (20.8, 5, 2.6, ORANGE, CREAM, 1.6))

    def disc(near):
        out = ""
        for rx, ry, w, base, light, span in rings:
            d = f"M{n(32 - rx)} 34A{rx} {ry} 0 0 {0 if near else 1} {n(32 + rx)} 34"
            # inner orbits run faster; the far half runs the other way, as an orbit does
            run = anim("stroke-dashoffset", [(0, 0), (span, -1 if near else 1, "lin")], span)
            out += path(d, fill="none", stroke=base, stroke_width=w)
            out += path(d, run, fill="none", stroke=light, stroke_width=w * 0.5, pathLength=1, stroke_dasharray=".3 .2 .12 .38")
        return out

    halo = (f'<circle cx="32" cy="32" r="17" fill="none" stroke="{ORANGE}" stroke-width="4.4"/>'
            f'<circle cx="32" cy="32" r="14.6" fill="#05070B" stroke="{CREAM}" stroke-width="1.5"/>')
    stars = "".join(fade(f'<circle cx="{x}" cy="{y}" r="1.6" fill="{MUTED}"/>', [(0, 1), (1.2, 0.15), (2.4, 1)], 2.4, begin=b)
                    for x, y, b in ((9, 11, 0), (54, 55, 0.7), (51, 7, 1.3)))
    return stars + f'<g transform="rotate(-16 32 32)">{disc(False)}{halo}{disc(True)}</g>'


def reveng():
    """Shake, crack, open. Then somebody closes it again."""
    dur, crack = 3.8, 1.2
    shackle = stroke("M20 32V21A12 12 0 0 1 44 21V32", color=STEEL_DARK, w=6)
    shackle = turn(move(shackle, [(0, (0, 0)), (crack, (0, 0), "lin"), (crack + 0.16, (0, -6), "out"), (3.2, (0, -6), "lin"), (3.45, (0, 0), "in")], dur),
                   [(0, 0), (crack + 0.1, 0, "lin"), (crack + 0.4, 24, "out"), (3.0, 24, "lin"), (3.25, 0)], dur, 44, 32)
    body = (rect(11, 29, 42, 32, 10, fill=RED) + path("M11 45H53V47C53 58 50 61 43 61H21C14 61 11 58 11 47Z", fill=RED_DARK, opacity=0.55)
            + f'<circle cx="32" cy="42" r="4.6" fill="{BG}"/>' + path("M30 43H34L35.4 53H28.6Z", fill=BG))
    glint = fade(f'<circle cx="32" cy="42" r="2.4" fill="{GOLD}"/>', [(0, 0), (crack, 1), (3.0, 0)], dur, rest=0, step=True)
    shake = [(0, 0), (0.5, 0, "lin")] + [(0.5 + 0.08 * i, (5 if i % 2 else -5)) for i in range(1, 8)] + [(crack, 0)]
    burst = fade("".join(stroke(d, color=ORANGE, w=2.6) for d in ("M10 22L4 17", "M8 31H1.5", "M55 25L61 21", "M57 34L63 35")),
                 [(0, 0), (crack, 0, "lin"), (crack + 0.05, 1, "lin"), (crack + 0.5, 0)], dur, rest=0)
    return burst + turn(shackle + body + glint, shake, dur, 32, 50)


# name: drawing, label, view box. The box leaves room for whatever flies out of the 64 square.
ICONS = {
    "notebook": (notebook, "Notebook being written", (0, -6, 72, 72)),
    "fire": (fire, "Burning flame", (-3, -6, 70, 70)),
    "swords": (swords, "Clashing swords", (0, 0, 64, 64)),
    "pin": (pin, "Pin holding a note", (-3, -7, 70, 70)),
    "crown": (crown, "Crown", (0, 0, 64, 64)),
    "bolt": (bolt, "Lightning bolt", (0, 0, 64, 64)),
    "styles": (styles, "Window full of liquid", (0, 0, 64, 64)),
    "branding": (branding, "BrainX mark", (0, 0, 64, 64)),
    "spacefetch": (spacefetch, "Black hole", (0, 0, 64, 64)),
    "reveng": (reveng, "Padlock being cracked open", (-3, -7, 70, 70)),
}
