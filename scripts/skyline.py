#!/usr/bin/env python3
"""Turns the last year of GitHub contributions into an isometric city by the sea.

In CI:     GITHUB_TOKEN=... GITHUB_USER=... python3 scripts/skyline.py dist
Locally:   python3 scripts/skyline.py dist --data days.json   ([[count, ...7 days], ...53 weeks])
"""
import json
import os
import sys
import urllib.request

from art import Canvas, Iso, n

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount weekday}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-skyline"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        payload = json.load(res)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for week in cal["weeks"]:
        days = [None] * 7
        for d in week["contributionDays"]:
            days[d["weekday"]] = d["contributionCount"]
        weeks.append(days)
    return weeks


def draw(weeks, theme):
    counts = [d for w in weeks for d in w if d]
    total, best = sum(counts), max(counts, default=0)
    active = len(counts)
    ordered = sorted(counts)
    # one very busy day must not flatten every other block
    cap = max(ordered[int(len(ordered) * .9)], 1) if ordered else 1
    cuts = [ordered[int(len(ordered) * q)] for q in (.25, .5, .75)] if ordered else [1, 2, 3]

    cell, gap = 20.0, 3.5
    cols = len(weeks)
    c = Canvas(1200, 780, theme, f"{total} GitHub contributions in the last year, drawn as an isometric city.")
    t = c.t
    c.css.append("@keyframes rise{from{transform:scaleY(.35)}to{transform:scaleY(1)}}"
                 ".rise{transform-box:fill-box;transform-origin:center bottom;animation:rise 1.4s cubic-bezier(.2,.8,.3,1) both}"
                 "@keyframes tide{to{stroke-dashoffset:-200}}.tide{animation:tide 16s linear infinite}")
    wx, dy = cols * cell, 7 * cell
    iso = Iso(c, 0, 0)
    # fit the strip to the canvas
    iso.ox = (1200 - (wx + dy) * 0.866) / 2 + dy * 0.866
    iso.oy = 110
    pad = 8
    for i in range(2):
        g = 22 + i * 22
        pts = iso.pts([(-g, -g, -30), (wx + g, -g, -30), (wx + g, dy + g, -30), (-g, dy + g, -30)])
        c.add(f'<polygon class="tide" points="{pts}" fill="none" stroke="{t["water"]}" stroke-width="2.4" '
              f'stroke-linecap="round" stroke-dasharray="{26 - i * 8} 40 8 32" opacity="{.6 - i * .2:.1f}"/>')
    c.add(iso.box(-pad, -pad, -30, wx + pad * 2 - gap, dy + pad * 2 - gap, 30, t["top"], t["left"], t["right"]))

    shade = {"light": [("#D9CFBD", "#CBBFA9"), ("#E5AD82", "#D59A6D"), ("#D57B48", "#C16A3A"), ("#BD581D", "#A54A15"), ("#8A3407", "#732A05")],
             "dark": [("#161A22", "#12151C"), ("#46220F", "#381B0C"), ("#72330C", "#5C2909"), ("#AF4E14", "#8F3F10"), ("#E07F3E", "#BD6730")]}[theme]
    cells = [(w, d, v) for w, week in enumerate(weeks) for d, v in enumerate(week) if v is not None]
    for w, d, v in sorted(cells, key=lambda q: (q[0] + q[1], q[0])):
        level = 0 if not v else 1 + sum(v > q for q in cuts)
        h = 3 if not v else 18 + min(v / cap, 1) ** 0.6 * 78 + max(v - cap, 0) / max(best - cap, 1) * 40
        box = iso.box(w * cell, d * cell, 0, cell - gap, cell - gap, h, t["levels"][level], *shade[level])
        if v:
            box = f'<g class="rise" style="animation-delay:{w * .035 + d * .02:.2f}s">{box}</g>'
        c.add(box)

    # numbers live in the two empty corners of the diagonal strip
    c.label(1188, 112, f"{total:,}", 120, "display", anchor="end", track=-2)
    c.label(1188, 160, "contributions in the last year", 30, "medium", t["sub"], "end")
    c.label(12, 636, f"{active} active days", 40, "display", t["accent"])
    c.label(12, 682, f"busiest day: {best} contributions", 30, "medium", t["sub"])
    c.label(12, 730, "redrawn every day", 22, "mono", t["muted"])
    return c.render()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "dist"
    if "--data" in sys.argv:
        with open(sys.argv[sys.argv.index("--data") + 1]) as f:
            weeks = json.load(f)
    else:
        weeks = fetch(os.environ["GITHUB_USER"], os.environ["GITHUB_TOKEN"])
    os.makedirs(out, exist_ok=True)
    for theme in ("light", "dark"):
        path = os.path.join(out, f"skyline-{theme}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(draw(weeks, theme))
        print(path, os.path.getsize(path))


if __name__ == "__main__":
    main()
