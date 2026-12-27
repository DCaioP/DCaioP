#!/usr/bin/env python3
"""Render the commit rhythm SVG from the GitHub contributions calendar.

Usage: GITHUB_TOKEN=... activity_graph.py <user> <out.svg> [days]
       activity_graph.py --sample <out.svg> [days]        fake calendar, to work on the drawing

The flame burns on the hottest day of the window, and next to the current streak while there is one.
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date, timedelta

from kit import BG, LINE, MUTED, RED, RED_LIGHT, TEXT, anim, fade, flame, n, path, squircle, svg, text, uid, width

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

W, H = 900, 320
PAD_L, PAD_R, PAD_T, PAD_B = 56, 32, 92, 46
GRID = "#21262D"


def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        body = json.load(resp)
    if "errors" in body:
        sys.exit(f"graphql error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def sample():
    rnd, today = random.Random(13), date.today()
    return [((today - timedelta(days=i)).isoformat(), max(0, round(rnd.gauss(6, 6))) if i > 9 else rnd.randint(2, 14))
            for i in range(180, -1, -1)]


def streak(days):
    """Days in a row up to today. An empty today does not break it: the day is not over."""
    counts = [c for _, c in days]
    if counts and counts[-1] == 0:
        counts.pop()
    run = 0
    for c in reversed(counts):
        if c == 0:
            break
        run += 1
    return run


def draw(days, run):
    counts = [c for _, c in days]
    peak = max(max(counts), 1)
    # round the y axis up to a tidy step
    step = max(1, -(-peak // 4))
    top = step * 4

    pw, ph = W - PAD_L - PAD_R, H - PAD_T - PAD_B
    floor = PAD_T + ph
    x = lambda i: PAD_L + pw * i / (len(days) - 1)
    y = lambda v: PAD_T + ph * (1 - v / top)
    pts = [(x(i), y(c)) for i, c in enumerate(counts)]
    line = "M" + "L".join(f"{n(px, 1)} {n(py, 1)}" for px, py in pts)

    # the line is drawn once per cycle and then held
    dur, start, end = 16, 0.3, 2.9
    fill, clip = uid("fill"), uid("reveal")
    card = squircle(1, 1, W - 2, H - 2, 30, 0.9)
    out = [
        f'<linearGradient id="{fill}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient>',
        path(card, fill=BG, stroke=LINE, stroke_width=2),
        text("Commit rhythm", 30, 46, 20, fill=RED),
        text(f"{sum(counts)} contributions, last {len(days)} days", 30, 68, 12.5, "medium", fill=MUTED),
    ]

    if run:
        label = f"{run} day streak"
        out.append(text(label, W - 32, 52, 20, "bold", "end", fill=TEXT))
        out.append(f'<g transform="translate({n(W - 32 - width(label, 20) - 50)} 14) scale(.64)">{flame()}</g>')

    for k in range(5):
        gy = y(step * k)
        out.append(path(f"M{PAD_L} {n(gy)}H{PAD_L + pw}", stroke=GRID))
        out.append(text(str(step * k), PAD_L - 12, gy + 4, 11.5, "medium", "end", fill=MUTED))
    for i in range(0, len(days), 7):
        d = date.fromisoformat(days[i][0])
        out.append(text(d.strftime("%b %d"), x(i), H - 20, 11.5, "medium", "middle", fill=MUTED))

    reveal = anim("width", [(0, 0), (start, 0, "lin"), (end, pw + 12), (dur - 0.5, pw + 12, "lin"), (dur, 0)], dur)
    dots = "".join(f'<circle cx="{n(px, 1)}" cy="{n(py, 1)}" r="3" fill="{RED_LIGHT}"/>' for px, py in pts)
    out.append(f'<clipPath id="{clip}"><rect x="{PAD_L - 6}" y="0" width="{pw + 12}" height="{H}">{reveal}</rect></clipPath>')
    out.append(f'<g clip-path="url(#{clip})">' + path(f"{line}L{PAD_L + pw} {floor}L{PAD_L} {floor}Z", fill=f"url(#{fill})")
               + path(line, fill="none", stroke=RED, stroke_width=2.5, stroke_linejoin="round") + dots + "</g>")

    if max(counts):
        # most recent day when several tie
        hot = len(counts) - 1 - counts[::-1].index(peak)
        px, py = pts[hot]
        born = start + (end - start) * 0.62
        fire = f'<g transform="translate({n(px - 14.7)} {n(py - 31)}) scale(.46)">{flame()}</g>'
        out.append(fade(fire, [(0, 0), (born, 0, "lin"), (born + 0.4, 1), (dur - 0.5, 1, "lin"), (dur, 0)], dur))
    return "".join(out)


def render(calendar, window=60):
    days, run = calendar[-window:], streak(calendar)
    label = f"Commit rhythm: {sum(c for _, c in days)} contributions in the last {len(days)} days, current streak of {run} days"
    return svg(W, H, lambda: draw(days, run), label)


def main():
    user, out = sys.argv[1], sys.argv[2]
    window = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    calendar = sample() if user == "--sample" else fetch(user, os.environ["GITHUB_TOKEN"])
    calendar = [d for d in calendar if d[0] <= date.today().isoformat()]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render(calendar, window))


if __name__ == "__main__":
    main()
