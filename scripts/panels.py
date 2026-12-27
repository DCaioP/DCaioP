"""The wide pieces of the README: typed header, notebook page, badges, footer."""
import math
from types import SimpleNamespace

from icons import MARKS, pencil, stroke
from kit import (GOLD, LINE, MUTED, ORANGE, RED, RED_LIGHT, anim, fade, g, ink, move, n,
                 path, pop, scale, squircle, text, turn, uid, width)


# ---------------------------------------------------------------- header

LINES = ["Hi, I'm Caio", "Dev / Reverse Engineer / Nerd", "Workaholic", "Infinite Potential"]
HEADER = (720, 92)


def header(crown, bolt):
    """Types each line, holds it, deletes it. The crown drops on Caio, the bolt strikes the last line."""
    w, _ = HEADER
    size, base, key, back = 34, 68, 0.065, 0.028
    adv = width("n", size)
    # when each line starts typing, is complete, starts being deleted, is gone
    spans, t = [], 0.3
    for line in LINES:
        done = t + len(line) * key
        hold = done + (2.4 if line in (LINES[0], LINES[-1]) else 1.5)
        spans.append((t, done, hold, hold + len(line) * back))
        t = spans[-1][3] + 0.35
    dur = t
    out, caret = "", [(0, (w / 2, 0))]
    for i, (line, (t0, done, hold, gone)) in enumerate(zip(LINES, spans)):
        x0 = (w - len(line) * adv) / 2
        keys = [(0, 0)] + [(t0 + k * key, k * adv) for k in range(1, len(line) + 1)]
        keys += [(hold + k * back, (len(line) - k) * adv) for k in range(1, len(line) + 1)]
        caret += [(t0, (x0, 0))] + [(tk, (x0 + v, 0)) for tk, v in keys[1:]]
        clip, full = uid(f"line{i}"), len(line) * adv
        body = text(line, x0, base, size, fill=RED)
        if i == 0:
            hat = f'<g transform="translate({n(x0 + 8 * adv - 7)} {n(base - 56)}) rotate(-14 17 30) scale(.53)">{crown()}</g>'
            drop = [(0, (0, -60)), (done + 0.1, (0, -60), "lin"), (done + 0.42, (0, 3), "in"), (done + 0.54, (0, -4), "out"),
                    (done + 0.68, (0, 0), "in"), (hold - 0.1, (0, 0), "lin"), (hold + 0.12, (0, -60), "in")]
            hat = move(hat, drop, dur)
        elif i == len(LINES) - 1:
            hat = f'<g transform="translate({n(x0 + full + 14)} {n(base - 38)}) scale(.72)">{bolt()}</g>'
            hat = scale(hat, pop(done + 0.1, hold - 0.1, dur, 1.35), dur, x0 + full + 36, base - 14, rest="0")
        else:
            hat = ""
        out += (f'<clipPath id="{clip}"><rect x="{n(x0)}" y="0" height="92" width="{n(full if i == 0 else 0)}">'
                f'{anim("width", keys, dur, step=True)}</rect></clipPath>{g(body, clip_path=f"url(#{clip})")}{hat}')
    blink = fade(f'<rect x="3" y="{base - 28}" width="3.5" height="35" rx="1.75" fill="{RED_LIGHT}"/>', [(0, 1), (0.5, 0)], 1, rest=0, step=True)
    return out + move(blink, caret, dur, step=True)


# ---------------------------------------------------------------- badges

def badge(label, icon, order, size=12, height=30):
    """A squircle chip. A glint crosses it, one chip after the other, so the row reads as a wave."""
    mark = MARKS[icon]
    pad, art = height * 0.42, height * 0.52
    w = round(pad * 2 + art + height * 0.28 + width(label, size, "medium"))

    def draw():
        dur, at = 7, 0.6 + order * 0.16
        shape, clip = squircle(0.75, 0.75, w - 1.5, height - 1.5, height * 0.36), uid("chip")
        k = art / mark["box"]
        inner = path(mark["d"], fill=RED, transform=mark.get("transform"))
        logo = f'<g transform="translate({n(pad)} {n((height - art) / 2)}) scale({k:.5f})">{inner}</g>'
        logo = scale(logo, [(0, 1), (at, 1, "lin"), (at + 0.18, 1.24, "out"), (at + 0.5, 1)], dur, pad + art / 2, height / 2)
        glint = move(path(f"M-26 0H-8L-22 {height}H-40Z", fill="#FFFFFF", opacity=0.16),
                     [(0, (0, 0)), (at, (0, 0), "lin"), (at + 0.8, (w + 44, 0))], dur, rest="-20 0")
        edge = fade(path(shape, fill="none", stroke=RED, stroke_width=1.5),
                    [(0, 0), (at, 0, "lin"), (at + 0.3, 0.9, "out"), (at + 1.3, 0)], dur, rest=0)
        return (f'<clipPath id="{clip}">{path(shape)}</clipPath>' + path(shape, fill="#0D1117", stroke=LINE, stroke_width=1.5)
                + g(glint, clip_path=f"url(#{clip})") + edge + logo
                + text(label, w - pad, height / 2 + size * 0.36, size, "medium", "end", fill="#C9D1D9"))

    return w, height, draw, label


# ---------------------------------------------------------------- notebook page

PAGE = (880, 344)
# The paper is the page's own background and the ink is softened: the sheet sits in the text instead of
# standing out from it.
PAPERS = {
    "dark": SimpleNamespace(paper="#0D1117", edge="#21262D", rule="#171C23", ink="#AEB7C1", accent="#D6453F", soft="#6E7681",
                            ring="#4A535E", hole="#05070B"),
    "light": SimpleNamespace(paper="#FFFFFF", edge="#D8DEE4", rule="#EDF0F3", ink="#57606A", accent="#D1383A", soft="#8C959F",
                             ring="#AFB8C1", hole="#D8DEE4"),
}
FOCUS = ["ERP integration", "Reverse engineering", "Automation", "Internal tools"]


def _gear(cx, cy, r, teeth, depth):
    out = []
    for i in range(teeth):
        for off, k in ((-0.30, r - depth), (-0.18, r), (0.18, r), (0.30, r - depth)):
            a = 2 * math.pi * (i + off) / teeth
            out.append(f"{n(cx + k * math.cos(a))} {n(cy + k * math.sin(a))}")
    return "M" + "L".join(out) + "Z"


def _doodle_erp(t, dur, c):
    """Two databases talking."""
    def base(x, y, a, b, color):
        lid = ink(f"M{x} {y}A14 5.5 0 1 1 {x + 28} {y}A14 5.5 0 1 1 {x} {y}Z", a, a + 0.25, dur, color)
        side = ink(f"M{x} {y}V{y + 32}A14 5.5 0 0 0 {x + 28} {y + 32}V{y}", a + 0.15, b, dur, color)
        return lid + side + ink(f"M{x} {y + 16}A14 5.5 0 0 0 {x + 28} {y + 16}", b - 0.1, b, dur, color)
    wires = ink("M34 26H46", t + 0.5, t + 0.6, dur, c.soft, 2) + ink("M46 46H34", t + 0.6, t + 0.7, dur, c.soft, 2)
    packets = ""
    for y, a, b, color in ((26, 31, 49, GOLD), (46, 49, 31, ORANGE)):
        dot = f'<circle cy="{y}" r="3.2" fill="{color}"/>'
        packets += fade(move(dot, [(0, (a, 0)), (1.1, (b, 0))], 1.1, rest=f"{(a + b) / 2} 0"), [(0, 0), (0.2, 1), (0.9, 1), (1.1, 0)], 1.1)
    packets = fade(packets, [(0, 0), (t + 0.8, 1)], dur, step=True)
    return base(3, 20, t, t + 0.4, c.ink) + base(49, 20, t + 0.2, t + 0.6, c.accent) + wires + packets


def _doodle_reverse(t, dur, c):
    """A chip under the magnifier."""
    pins = "".join(f"M{x} 12V5M{x} 60V67M12 {x}H5M60 {x}H67" for x in (24, 36, 48))
    chip = (ink(squircle(12, 12, 48, 48, 9), t, t + 0.35, dur, c.ink) + ink(pins, t + 0.3, t + 0.5, dur, c.soft, 2.4))
    bits = "".join(text(ch, x, y, 13, "bold", "middle", fill=c.soft) for ch, x, y in
                   (("0", 26, 31), ("1", 36, 31), ("1", 46, 31), ("1", 26, 47), ("0", 36, 47), ("1", 46, 47)))
    bits = fade(bits, [(0, 0), (t + 0.5, 1)], dur, step=True)
    glass = (f'<circle r="13" fill="{c.paper}" fill-opacity=".55"/>' + ink("M-13 0A13 13 0 1 1 13 0A13 13 0 1 1 -13 0Z", t + 0.45, t + 0.65, dur, c.accent, 3)
             + ink("M9.5 9.5L20 20", t + 0.6, t + 0.72, dur, c.accent, 4.5))
    orbit = [(0, (28, 28)), (1.0, (44, 27)), (2.0, (45, 43)), (3.0, (27, 44)), (4.0, (28, 28))]
    return chip + bits + fade(move(glass, orbit, 4, rest="44 42"), [(0, 0), (t + 0.45, 1)], dur, step=True)


def _doodle_automation(t, dur, c):
    """Two gears in mesh: 10 teeth drive 7, so the ratio of their speeds is 7 to 10."""
    big = turn(ink(_gear(27, 40, 22, 10, 6), t, t + 0.45, dur, c.ink) + ink("M20 40A7 7 0 1 1 34 40A7 7 0 1 1 20 40Z", t + 0.3, t + 0.5, dur, c.ink),
               [(0, 0), (10, 360, "lin")], 10, 27, 40)
    small = turn(ink(_gear(58, 20, 16, 7, 6), t + 0.3, t + 0.65, dur, c.accent) + ink("M54 20A4 4 0 1 1 62 20A4 4 0 1 1 54 20Z", t + 0.55, t + 0.7, dur, c.accent),
                 [(0, 0), (7, -360, "lin")], 7, 58, 20)
    return big + small


def _doodle_tools(t, dur, c):
    """A terminal waiting for the next command."""
    frame = ink(squircle(3, 9, 66, 54, 11), t, t + 0.35, dur, c.ink) + ink("M4 24H68", t + 0.3, t + 0.42, dur, c.ink, 2)
    dots = "".join(f'<circle cx="{x}" cy="17" r="2.2" fill="{dot}"/>' for x, dot in ((13, c.accent), (21, GOLD), (29, c.soft)))
    dots = fade(dots, [(0, 0), (t + 0.4, 1)], dur, step=True)
    prompt = ink("M14 34L23 42L14 50", t + 0.45, t + 0.62, dur, c.accent, 3.4)
    cursor = fade(path("M29 50H43", stroke=c.accent, stroke_width=3.4, stroke_linecap="round"), [(0, 1), (0.5, 0)], 1, step=True)
    return frame + dots + prompt + fade(cursor, [(0, 0), (t + 0.65, 1)], dur, step=True)


DOODLES = [_doodle_erp, _doodle_reverse, _doodle_automation, _doodle_tools]


def notebook_page(theme):
    """A page written by hand, held long enough to read, then torn off towards the spine."""
    c = PAPERS[theme]
    w, h = PAGE
    dur, turn_at, spine = 18, 17.0, 46
    track, words = [], []

    def write(s, x, y, size, t, color, speed=0.05):
        """Reveal s left to right with the pencil on it. Returns the end time and x."""
        end, w_ = t + len(s) * speed, width(s, size, "hand")
        clip = uid(f"w{len(words)}")
        words.append(
            f'<clipPath id="{clip}"><rect x="{n(x - 4)}" y="{n(y - size)}" height="{n(size * 1.4)}" width="{n(w_ + 8)}">'
            f'{anim("width", [(0, 0), (t, 0, "lin"), (end, w_ + 8, "lin")], dur)}</rect></clipPath>'
            + g(text(s, x, y, size, "hand", fill=color), clip_path=f"url(#{clip})"))
        steps = max(2, round((end - t) / 0.07))
        track.extend((t + (end - t) * i / steps, (x + w_ * i / steps, y - size * (0.42 if i % 2 else 0.04)), "lin") for i in range(steps + 1))
        return end + 0.16, x + w_

    t = 0.35
    for key, value, x, y in (("name:", "Caio Pontes", 104, 66), ("alias:", "DCaioP", 478, 66)):
        t, x = write(key, x, y, 36, t, c.accent)
        t, _ = write(value, x + 14, y, 36, t, c.ink)
    t, _ = write("focus:", 104, 114, 36, t, c.accent)
    for i, (label, doodle) in enumerate(zip(FOCUS, DOODLES)):
        x, y = (112, 486)[i % 2], (138, 234)[i // 2]
        words.append(f'<g transform="translate({x} {y})">{doodle(t, dur, c)}</g>')
        track.extend((t + 0.72 * k / 10, (x + 36 + 26 * math.cos(k * 1.9), y + 36 + 24 * math.sin(k * 1.9))) for k in range(11))
        t, _ = write(label, x + 92, y + 48, 32, t + 0.8, c.ink, 0.042)
    track.append((t + 0.7, (812, 318)))
    track.append((turn_at, (812, 318), "lin"))
    track.append((turn_at + 0.7, (150, 40)))
    track.append((dur, track[0][1]))

    sheet = squircle(1, 1, w - 2, h - 2, 34, 0.9)
    paper = path(sheet, fill=c.paper, stroke=c.edge, stroke_width=2)
    ruled = "".join(f"M2 {y}H{w - 2}" for y in range(72, h, 48))
    paper += path(ruled, stroke=c.rule, stroke_width=1.6) + path(f"M84 2V{h - 2}", stroke=c.accent, stroke_width=1.6, opacity=0.3)
    shade = fade(path(sheet, fill="#000000"), [(0, 0), (turn_at, 0, "lin"), (turn_at + 0.75, 0.3)], dur, rest=0)
    page = scale(paper + "".join(words) + shade, [(0, (1, 1)), (turn_at, (1, 1), "lin"), (turn_at + 0.75, (0, 1), "in"), (dur - 0.02, (0, 1), "lin"), (dur, (1, 1), "lin")],
                 dur, cx=spine)
    rings = "".join(
        f'<circle cx="{spine}" cy="{n(y)}" r="6.5" fill="{c.hole}"/>' + stroke(f"M{spine} {n(y)}C{spine - 16} {n(y - 15)} {spine - 38} {n(y - 11)} {spine - 38} {n(y - 1)}", color=c.ring, w=3.4)
        for y in (h * (i + 0.5) / 7 + 4 for i in range(7)))
    return paper + page + rings + move(pencil(1.35), track, dur, rest="812 318")


# ---------------------------------------------------------------- footer

FOOTER = (720, 84)


def footer(bolt):
    """The motto. "Plus Ultra!" lands like a punch."""
    w, h = FOOTER
    dur, hit, size, base = 4.6, 0.9, 27, 52
    quiet, loud = "Go beyond your limits.", "Plus Ultra!"
    gap = width(" ", size)
    x = (w - width(quiet + loud, size) - gap) / 2
    mid = x + width(quiet, size) + gap + width(loud, size) / 2
    slam = [(0, 1), (0.4, 1, "lin"), (hit - 0.14, 1.12), (hit, 0.92, "in"), (hit + 0.14, 1.05, "out"), (hit + 0.3, 1)]
    half = width(loud, size) / 2
    speed = "".join(f"M{n(mid + c * (half + 6))} {n(base - 9 + s * 24)}L{n(mid + c * (half + 6) + c * 15)} {n(base - 9 + s * 35)}"
                    for c, s in ((-0.75, -1), (-0.25, -1), (0.25, -1), (0.75, -1), (-0.75, 1), (-0.25, 1), (0.25, 1), (0.75, 1)))
    speed = fade(stroke(speed, color=ORANGE, w=2.6), [(0, 0), (hit, 0, "lin"), (hit + 0.03, 1, "lin"), (hit + 0.5, 0)], dur, rest=0)
    bolts = "".join(f'<g transform="translate({n(bx)} {base - 32}) scale(.7)">{bolt()}</g>' for bx in (x - 62, w - x + 17))
    return (text(quiet, x, base, size, "bold", fill=MUTED) + speed
            + scale(text(loud, mid, base, size, "bold", "middle", fill=RED), slam, dur, mid, base - 9) + bolts)
